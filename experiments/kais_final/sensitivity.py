"""Post-initial-result training-budget sensitivity. New synthetic test cohort,
original train/validation only, checkpoints/architectural settings selected on validation.
No re-use of the previously evaluated test packages.
"""
import argparse
import copy
import hashlib
import json
import math
import os
from pathlib import Path
import random
import sys
import time
from types import SimpleNamespace
import networkx as nx
import numpy as np
import torch
from torch_geometric.loader import DataLoader
from torch_geometric.nn.models.autoencoder import GAE
from sklearn.metrics import average_precision_score,roc_auc_score,balanced_accuracy_score,precision_recall_fscore_support
import corpus
import corpus_sensitivity
import graph as adapter

ROOT=corpus.ROOT

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--seed",type=int,required=True,choices=[3407,3408,3409])
    seed=parser.parse_args().seed
    out=ROOT/"results/kais_comparative_final"/f"sensitivity-{seed}"
    out.mkdir(parents=True,exist_ok=True)
    old=corpus.generate()
    fresh=corpus_sensitivity.generate()
    cases=[c for c in old if c["split"]!="test"]+[c for c in fresh if c["split"]=="test"]
    assert len(cases)==700 and len({c["id"] for c in cases})==700
    assert {c["group"] for c in cases if c["split"]=="test"}.isdisjoint({c["group"] for c in old})
    hashes={"inputs.json":corpus.write(out/"inputs.json",[{k:c[k] for k in ("id","group","split","raw")} for c in cases]),
            "oracle.json":corpus.write(out/"oracle.json",[{k:c[k] for k in ("id","group","split","variant","expected","integrity_witnesses","reason")} for c in cases])}
    print("SENSITIVITY_FREEZE",json.dumps(hashes,sort_keys=True),flush=True)
    terms=adapter.terms_from_profile();v=adapter.vocab(terms)
    def sig(g):return nx.weisfeiler_lehman_graph_hash(g,node_attr="color",iterations=5)
    previously_seen={sig(adapter.build(c["raw"],terms)[0]) for c in old if c["split"]=="test"}
    rows=[]
    for c in cases:
        g,colors=adapter.build(c["raw"],terms)
        rows.append(dict(id=c["id"],group=c["group"],split=c["split"],y=int(not c["expected"]["authorized"]),
            signature=sig(g),data=adapter.tensor(g,colors,v)))
    train_sig={r["signature"] for r in rows if r["split"]=="train"}
    val=[r for r in rows if r["split"]=="val" and r["signature"] not in train_sig]
    test=[r for r in rows if r["split"]=="test" and r["signature"] not in train_sig|{q["signature"] for q in val}|previously_seen]
    train=[r for r in rows if r["split"]=="train" and r["y"]==0]
    audit=dict(train_normals=len(train),val_n=len(val),test_n=len(test),
        val_excluded=140-len(val),test_excluded=140-len(test),test_groups=len({r["group"] for r in test}),
        test_codes=sorted({code for c in cases if c["split"]=="test" for code in c["expected"]["integrity"]}),
        prior_test_signatures=len(previously_seen),new_test_disjoint_from_old_groups=True)
    print("SENSITIVITY_AUDIT",json.dumps(audit,sort_keys=True),flush=True)
    if len(val)<30 or len(test)<30 or {r["y"] for r in val}!={0,1} or {r["y"] for r in test}!={0,1}:
        corpus.write(out/"summary.json",dict(status="BLOCKED graph signature coverage",audit=audit,hashes=hashes,seed=seed,run_id=os.getenv("GITHUB_RUN_ID")))
        return
    sys.path.insert(0,os.environ["GLADPRO_ROOT"])
    from model import GAD_Explainer
    torch.set_num_threads(2);torch.use_deterministic_algorithms(True,warn_only=True)
    # Both configs fixed in code before this fresh cohort is executed.
    configs=[dict(name="small",hidden_dim=64,out_dim=32,regular=50),
             dict(name="upstream_smoke_dims",hidden_dim=128,out_dim=64,regular=500)]
    checkpoints=(15,50,100)
    vy=[r["y"] for r in val]
    candidates=[];best=None;st=time.perf_counter()
    for cfg in configs:
        random.seed(seed);np.random.seed(seed);torch.manual_seed(seed)
        args=SimpleNamespace(device=torch.device("cpu"),hidden_dim=cfg["hidden_dim"],out_dim=cfg["out_dim"],conv_layers=2,
          pooling_type="max",dropout=.3,r=.7,batch_size=8,n_prot=3,lr=1e-3,
          kl=.5,nce=.5,regular=cfg["regular"],gae=1)
        model=GAE(GAD_Explainer(args,len(v)))
        opt=torch.optim.Adam(model.parameters(),lr=args.lr)
        loader=DataLoader([r["data"] for r in train],batch_size=8,shuffle=False)
        model.encoder.init_prototypes(loader)
        for epoch in range(1,max(checkpoints)+1):
            model.train();total=0.
            for j,g in enumerate(loader):
                opt.zero_grad()
                kl,nce,sim,_,_,_,_,node=model.encode(g,j)
                gae=model.recon_loss(node,g.edge_index)
                reg=(torch.norm(torch.sum(sim,axis=0))/sim.shape[0]*np.sqrt(sim.shape[1])-1)/(np.sqrt(sim.shape[1])-1)
                loss=args.kl*kl+args.nce*nce+args.regular*reg+args.gae*gae
                assert torch.isfinite(loss)
                loss.backward();opt.step();total+=float(loss.detach())
            if epoch in checkpoints:
                vs=adapter.scores(model,val)
                au=roc_auc_score(vy,vs);ap=average_precision_score(vy,vs)
                row=dict(config=cfg,epoch=epoch,val_auc=au,val_ap=ap,train_loss=total/len(loader))
                candidates.append(row)
                print("SENSITIVITY_CANDIDATE",seed,json.dumps(row,sort_keys=True),flush=True)
                # Select by validation AUC, AP secondary, earlier epoch and smaller dims on ties.
                key=(au,ap,-epoch,-cfg["hidden_dim"])
                if best is None or key>best[0]:
                    best=(key,copy.deepcopy(row),copy.deepcopy(model.state_dict()),args,vs)
    _,selected,state,args,vs=best
    threshold=max(sorted(set(vs+[math.nextafter(max(vs),math.inf)])),
        key=lambda t:(balanced_accuracy_score(vy,[x>=t for x in vs]),t))
    corpus.write(out/"selection.json",dict(candidates=candidates,selected=selected,threshold=threshold,
        rule="max validation AUC, AP then earlier epoch/smaller dimensions; threshold balanced accuracy ties conservative"))
    torch.save(state,out/"selected_checkpoint.pt")
    print("SENSITIVITY_SELECTED",seed,json.dumps(dict(selected=selected,threshold=threshold),sort_keys=True),flush=True)
    model=GAE(GAD_Explainer(args,len(v)));model.load_state_dict(state)
    ts=adapter.scores(model,test);ty=[r["y"] for r in test]
    pred=[int(x>=threshold) for x in ts]
    p,r,f,_=precision_recall_fscore_support(ty,pred,average="binary",zero_division=0)
    summary=dict(status="fresh-cohort post-hoc training-budget sensitivity, not published headline reproduction",seed=seed,
       run_id=os.getenv("GITHUB_RUN_ID"),head=os.getenv("GITHUB_SHA"),hashes=hashes,audit=audit,selected=selected,
       threshold=threshold,train_seconds=time.perf_counter()-st,test_auc=roc_auc_score(ty,ts),test_ap=average_precision_score(ty,ts),
       precision=p,recall=r,f1=f,balanced_accuracy=balanced_accuracy_score(ty,pred),
       false_authorization=sum(y==1 and z==0 for y,z in zip(ty,pred)),false_refusal=sum(y==0 and z==1 for y,z in zip(ty,pred)),
       test_anomaly=sum(ty),test_clean=len(ty)-sum(ty))
    corpus.write(out/"predictions.json",[dict(id=r["id"],group=r["group"],score=x,label=y,prediction=z) for r,x,y,z in zip(test,ts,ty,pred)])
    corpus.write(out/"summary.json",summary)
    print("SENSITIVITY_SUMMARY",json.dumps(summary,sort_keys=True),flush=True)
if __name__=="__main__":main()
