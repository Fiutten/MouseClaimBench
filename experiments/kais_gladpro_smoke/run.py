"""Upstream GLADPro BA-TYPE smoke only. One fixed epoch, one split, no model selection.
Run inside pinned upstream checkout; does not modify or reproduce headline paper metrics.
"""
import json
import math
import os
from pathlib import Path
import random
import sys
import hashlib
import subprocess
import numpy as np
import torch

sys.path.insert(0,str(Path.cwd()))
from utils import load_args
from data_loader import load_data
from main import run_split

args=load_args()
assert args.dataset=="BA-TYPE" and args.n_split==1 and args.epochs==1
assert args.device.type=="cpu"
args.explain=True
seed=args.seed
random.seed(seed)
np.random.seed(seed)
torch.manual_seed(seed)
torch.set_num_threads(2)
torch.use_deterministic_algorithms(True, warn_only=True)
graphs, folds=load_data(args,0)
train,test,explain=folds
assert not set(train)&set(test)
assert set(explain)<=set(test)
assert all(int(graphs[i].y.item())==0 for i in train)
labels=[int(graphs[i].y.item()) for i in test]
assert set(labels)=={0,1}
print("GLADPRO_SPLIT",json.dumps(dict(train=len(train),test=len(test),test_anomalies=sum(labels),
         train_indices_hash=hashlib.sha256(json.dumps(list(map(int,train))).encode()).hexdigest(),
         test_indices_hash=hashlib.sha256(json.dumps(list(map(int,test))).encode()).hexdigest())),flush=True)
auc,node,gnode,edge,gedge,_,_=run_split(args,graphs,folds,0,0,0)
metrics={k:float(v[0]) for k,v in dict(graph_auc=auc,node_auc=node,global_node_auc=gnode,
         edge_auc=edge,global_edge_auc=gedge).items() if len(v)==1}
assert len(metrics)==5 and all(math.isfinite(x) and 0<=x<=1 for x in metrics.values())
# A finite number confirms compatibility only, not reproduction of published efficacy.
out=dict(status="upstream code compatibility smoke only, not MCB comparison or headline reproduction",
         upstream_commit=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
         dataset=args.dataset,epochs=1,splits=1,seed=seed,train=len(train),test=len(test),
         test_anomalies=sum(labels),metrics=metrics,torch=torch.__version__,python=sys.version,
         run_id=os.getenv("GITHUB_RUN_ID"),head=os.getenv("GITHUB_SHA"))
Path(os.environ["GLADPRO_OUT"]).write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
print("GLADPRO_SUMMARY",json.dumps(out,sort_keys=True),flush=True)
