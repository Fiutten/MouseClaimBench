"""GLADPro on synthetic evidence package graphs, not scientific truth.
Preserve typed occurrence structure and equality without lexical identifiers.
The graph task is detection of specification-defined anomalous packages.
"""
import argparse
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
from torch_geometric.data import Data
from torch_geometric.loader import DataLoader
from torch_geometric.nn.models.autoencoder import GAE
from sklearn.metrics import average_precision_score,roc_auc_score,balanced_accuracy_score,precision_recall_fscore_support

from corpus import ROOT,freeze,write,canon
OUT=ROOT/"results/kais_comparative_final/graph"

# Feature schema fixed without inspecting labels. Vocabulary of node/edge
# roles and public profile terms is known before training.
ROLES=["package","requirement","block","observation","artifact","artifact_id",
       "lineage","attestation","independence","disjointness","value","relation"]
REL=["required","block","observation","artifact","identifier","parent","cohort","study","generation",
     "declared_hash","observed_hash","lineage","ref","attestation","independence","disjointness",
     "left","right","name","status","metadata","required_obs","claim","profile_id",
     "profile_version","profile_hash","expected_profile_id","expected_profile_version","expected_profile_hash"]
STATUSES=["passed","failed","unknown","not_applicable","requires_review"]
def present(x):
    return not (x is None or isinstance(x,str) and not x.strip() or isinstance(x,(list,dict)) and not x)
def value_kind(x):
    return type(x).__name__+":"+str(present(x))

def build(raw,terms):
    g=nx.Graph()
    colors=[]; nodes={}
    def new(role,tag=""):
        i=len(colors); colors.append(role+"|"+tag); g.add_node(i,color=colors[-1]); return i
    def val(kind,x,tag=""):
        # Equality is explicit via shared nodes; identifier strings never become features.
        key=(kind,canon(x))
        if key not in nodes: nodes[key]=new("value",tag or kind)
        return nodes[key]
    def rel(a,r,b):
        z=new("relation",r);g.add_edge(a,z);g.add_edge(z,b)
    def lit(a,r,kind,x,tag=""):rel(a,r,val(kind,x,tag))
    def aid(x):return val("artifact_id",x,"artifact_id")
    def term(a,r,x):lit(a,r,"schema",x,"schema:"+x if x in terms else "schema:unknown")
    p=new("package")
    term(p,"claim",raw["claim"])
    m=raw["manifest"]
    for k in ("profile_id","profile_version","profile_hash"):
        lit(p,k,k,m[k]);lit(p,"expected_"+k,k,raw["policy"]["identity"][k])
    for n in raw["policy"]["required"]:
        r=new("requirement");rel(p,"required",r);term(r,"name",n)
        for f in raw["policy"]["observations"][n]:term(r,"required_obs",n+"."+f)
    for n,b in raw["blocks"].items():
        x=new("block");rel(p,"block",x);term(x,"name",n)
        term(x,"status",b["status"])
        for f in ("source","rule","rationale"):
            z=new("observation","meta:"+f+":"+value_kind(b.get(f)));rel(x,"metadata",z)
        for f,v in b["observations"].items():
            z=new("observation",value_kind(v));rel(x,"observation",z);term(z,"name",n+"."+f)
    import re
    for a in m["artifacts"]:
        x=new("artifact");rel(p,"artifact",x);rel(x,"identifier",aid(a["artifact_id"]))
        for k,r in (("declared_sha256","declared_hash"),("observed_sha256","observed_hash")):
            v=a[k];lit(x,r,"hash",v,"hash:valid" if re.fullmatch(r"sha256:[0-9a-f]{64}",v) else "hash:invalid")
        for r,k in (("study","study_id"),("generation","data_generation_id")):
            lit(x,r,r,a[k],r+":"+str(present(a[k])))
        for v in a["derived_from"]:rel(x,"parent",aid(v))
        for v in a["cohorts"]:lit(x,"cohort","cohort",v)
    for n,ids in m["block_artifacts"]:
        x=new("lineage");rel(p,"lineage",x);term(x,"name",n)
        for a in ids:rel(x,"ref",aid(a))
    for a in m["attestations"]:
        x=new("attestation");rel(p,"attestation",x);term(x,"name",a["block_name"])
        term(x,"status",a["status"]);rel(x,"ref",aid(a["artifact_id"]))
    for k,r in (("independent_artifact_pairs","independence"),("disjoint_cohort_pairs","disjointness")):
        for left,right in m[k]:
            x=new(r);rel(p,r,x);rel(x,"left",aid(left));rel(x,"right",aid(right))
    # Node colors represent schema roles and raw primitive types, no case identifiers,
    # mutation tags, expected decisions or MCB outputs. No arbitrary literal feature.
    return g,colors

def terms_from_profile():
    import yaml
    from corpus import PROFILE
    p=yaml.safe_load(PROFILE.read_text())
    return set(STATUSES)|{x["id"] for x in p["claims"]}|{b["id"] for b in p["evidence_blocks"]}|{b["id"]+"."+f for b in p["evidence_blocks"] for f in b["required_observations_when_passed"]}

def vocab(terms):
    kinds=[t+":"+str(p) for t in ("NoneType","str","bool","int","float","list","dict") for p in (False,True)]
    labels={r+"|" for r in ROLES}
    labels|={"relation|"+r for r in REL}
    labels|={"value|schema:"+t for t in terms|{"unknown"}}
    labels|={"observation|"+k for k in kinds}
    labels|={"observation|meta:"+f+":"+k for f in ("source","rule","rationale") for k in kinds}
    labels|={"value|"+v for v in ("artifact_id","hash:valid","hash:invalid","cohort","profile_id","profile_version","profile_hash","study:True","study:False","generation:True","generation:False")}
    return {v:i for i,v in enumerate(sorted(labels))}

def tensor(g,colors,v):
    # Directed edge representation of undirected, typed reified relations.
    x=torch.zeros((len(colors),len(v)),dtype=torch.float32)
    for i,c in enumerate(colors): x[i,v[c]]=1
    edges=[e for a,b in g.edges for e in ((a,b),(b,a))]
    return Data(x=x,edge_index=torch.tensor(edges,dtype=torch.long).T.contiguous())

def scores(model,rows,batch=16):
    out=[]
    model.eval()
    with torch.no_grad():
        for g in DataLoader([r["data"] for r in rows],batch_size=batch,shuffle=False):
            _,_,sim,_,_,_,_,_=model.encode(g)
            out.extend((-sim.max(dim=-1).values).cpu().tolist())
    assert len(out)==len(rows) and all(math.isfinite(x) for x in out)
    return out

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    cases,hashes=freeze(OUT)
    terms=terms_from_profile();v=vocab(terms)
    # Verify graph-level observable representation; identical color-WL signatures
    # can be non-isomorphic, so conservatively exclude collisions from validation/test.
    rows=[]; byhash={}
    for c in cases:
        g,colors=build(c["raw"],terms)
        h=nx.weisfeiler_lehman_graph_hash(g,node_attr="color",iterations=5)
        r=dict(id=c["id"],group=c["group"],split=c["split"],y=int(not c["expected"]["authorized"]),
            signature=h,data=tensor(g,colors,v))
        rows.append(r);byhash.setdefault(h,[]).append(r)
    train_sig={r["signature"] for r in rows if r["split"]=="train"}
    val=[r for r in rows if r["split"]=="val" and r["signature"] not in train_sig]
    val_sig={r["signature"] for r in val}
    test=[r for r in rows if r["split"]=="test" and r["signature"] not in train_sig|val_sig]
    train=[r for r in rows if r["split"]=="train" and r["y"]==0]
    all_collisions=[dict(signature=h,ids=[r["id"] for r in rs],splits=sorted({r["split"] for r in rs}),labels=sorted({r["y"] for r in rs})) for h,rs in byhash.items() if len({r["split"] for r in rs})>1 or len({r["y"] for r in rs})>1]
    audit=dict(n=len(rows),train_normals=len(train),val_retained=len(val),test_retained=len(test),
       val_excluded=140-len(val),test_excluded=140-len(test),collision_groups=len(all_collisions),
       mixed_label_signatures=sum(len(x["labels"])>1 for x in all_collisions),
       train_groups=len({r["group"] for r in train}),val_groups=len({r["group"] for r in val}),test_groups=len({r["group"] for r in test}),
       val_classes=sorted({r["y"] for r in val}),test_classes=sorted({r["y"] for r in test}),
       vocabulary=len(v),rule="exclude val signatures present in any train row; exclude test signatures present in any train row or retained validation; conservative WL, not graph-isomorphism proof")
    write(OUT/"representation_audit.json",audit);write(OUT/"collisions.json",all_collisions)
    print("GRAPH_AUDIT",json.dumps(audit,sort_keys=True),flush=True)
    # No result if coverage collapses. Report exclusions even when sufficient.
    if len(val)<30 or len(test)<30 or {r["y"] for r in val}!={0,1} or {r["y"] for r in test}!={0,1}:
        write(OUT/"summary.json",dict(status="BLOCKED representation collisions or missing class",audit=audit,hashes=hashes,run_id=os.getenv("GITHUB_RUN_ID")))
        print("GRAPH_BLOCKED",flush=True);return
    # Original upstream model and loss. Fixed ordered batches prevent prototype
    # assignment misalignment across epochs. No prototype deletion, fixed 15 epochs.
    # No test predictions until checkpoint and threshold locked via validation.
    sys.path.insert(0,os.environ["GLADPRO_ROOT"])
    from model import GAD_Explainer
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True,warn_only=True)
    seeds=[3407,3408,3409]; allres=[]; predictions=[]
    for seed in seeds:
        random.seed(seed);np.random.seed(seed);torch.manual_seed(seed)
        args=SimpleNamespace(device=torch.device("cpu"),hidden_dim=64,out_dim=32,conv_layers=2,
          pooling_type="max",dropout=.3,r=.7,batch_size=8,n_prot=3,lr=1e-3,
          kl=.5,nce=.5,regular=50,gae=1)
        model=GAE(GAD_Explainer(args,len(v)))
        opt=torch.optim.Adam(model.parameters(),lr=args.lr)
        loader=DataLoader([r["data"] for r in train],batch_size=args.batch_size,shuffle=False)
        model.encoder.init_prototypes(loader)
        start=time.perf_counter();losses=[]
        for epoch in range(15):
            model.train();total=0.
            for j,g in enumerate(loader):
                opt.zero_grad()
                kl,nce,sim,_,_,_,_,node=model.encode(g,j)
                gae=model.recon_loss(node,g.edge_index)
                reg=(torch.norm(torch.sum(sim,axis=0))/sim.shape[0]*np.sqrt(sim.shape[1])-1)/(np.sqrt(sim.shape[1])-1)
                loss=args.kl*kl+args.nce*nce+args.regular*reg+args.gae*gae
                assert torch.isfinite(loss)
                loss.backward();opt.step();total+=float(loss.detach())
            losses.append(total/len(loader))
        train_seconds=time.perf_counter()-start
        vs=scores(model,val); vy=[r["y"] for r in val]
        # Fixed epoch; only threshold tuned on validation. Include all-negative candidate.
        candidates=sorted(set(vs+[math.nextafter(max(vs),math.inf)]))
        threshold=max(candidates,key=lambda t:(balanced_accuracy_score(vy,[x>=t for x in vs]),t))
        ts=scores(model,test); ty=[r["y"] for r in test]
        pred=[int(x>=threshold) for x in ts]
        p,r,f,_=precision_recall_fscore_support(ty,pred,average="binary",zero_division=0)
        res=dict(seed=seed,epochs=15,threshold=threshold,train_seconds=train_seconds,
          val_auc=roc_auc_score(vy,vs),test_auc=roc_auc_score(ty,ts),test_ap=average_precision_score(ty,ts),
          precision=p,recall=r,f1=f,balanced_accuracy=balanced_accuracy_score(ty,pred),
          false_authorization=sum(y==1 and z==0 for y,z in zip(ty,pred)),
          false_refusal=sum(y==0 and z==1 for y,z in zip(ty,pred)),
          test_anomaly=sum(ty),test_clean=len(ty)-sum(ty),train_loss=losses)
        allres.append(res)
        predictions.extend(dict(seed=seed,id=r["id"],group=r["group"],score=x,label=y,prediction=z) for r,x,y,z in zip(test,ts,ty,pred))
        print("GRAPH_SEED",json.dumps(res,sort_keys=True),flush=True)
        write(OUT/"predictions.json",predictions);write(OUT/"seeds.json",allres)
    summary=dict(status="grouped synthetic anomaly detection; not direct scientific authorization or published metric replication",
        run_id=os.getenv("GITHUB_RUN_ID"),head=os.getenv("GITHUB_SHA"),hashes=hashes,audit=audit,
        seeds=allres,mean={k:float(np.mean([r[k] for r in allres])) for k in ("test_auc","test_ap","precision","recall","f1","balanced_accuracy")},
        limitations="authored labels, shared mutation templates, conservative WL exclusions; no artifact witness localization claim; graph retains decision-relevant relations and presence/type, not every raw literal; no human review")
    write(OUT/"summary.json",summary)
    print("FINAL_GRAPH_SUMMARY",json.dumps(summary,sort_keys=True),flush=True)

if __name__=="__main__":main()
