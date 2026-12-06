"""Grouped synthetic held-out policy evaluation; no test tuning.
Same corpus used for graph subtask, separately. B3 uses independent OPA check
outputs as a score layer, not a separately trained scientific method.
"""
import importlib.util
import json
import os
from pathlib import Path
import random
import statistics
import sys
import time

from corpus import ROOT,freeze,write
from mousebrainbench.knowledge.authorization import load_authorization_profile_v2
from sklearn.metrics import precision_recall_fscore_support,balanced_accuracy_score

def module(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
opa=module("opa_pilot","experiments/kais_opa_pilot/run.py")
b1=module("b1","experiments/kais_shacl_pilot/run.py")
b4=module("b4","experiments/kais_shifty_pilot/run.py")
OUT=ROOT/"results/kais_comparative_final/policy"

def tokens(d):
    return {f"{k}:{v}" for k in ("structural","domain","integrity") for v in d[k]}
def score(c,d):
    # Fixed positive weights over available check opportunities (not oracle).
    n=len(c["raw"]["policy"]["required"])
    total=1+3*n+n+13 # identity, block/metadata/observation, domain, integrity
    return 1-len(tokens(d))/total
def metrics(rows,name):
    known=[r for r in rows if "output" in r[name]]
    tp=fp=fn=0
    for r in known:
        a,b=tokens(r["expected"]),tokens(r[name]["output"])
        tp+=len(a&b); fp+=len(b-a); fn+=len(a-b)
    p=tp/(tp+fp) if tp+fp else None
    rec=tp/(tp+fn) if tp+fn else None
    ts=[r[name]["seconds"] for r in known]
    return dict(n=len(rows),evaluated=len(known),errors=len(rows)-len(known),
      decision_exact=sum(r[name]["output"]["authorized"]==r["expected"]["authorized"] for r in known),
      normalized_exact=sum(r[name]["output"]==r["expected"] for r in known),
      false_authorization=sum(r[name]["output"]["authorized"] and not r["expected"]["authorized"] for r in known),
      false_refusal=sum(not r[name]["output"]["authorized"] and r["expected"]["authorized"] for r in known),
      deficit_micro_p=p,deficit_micro_r=rec,deficit_micro_f1=2*p*rec/(p+rec) if p is not None and rec is not None and p+rec else None,
      median_seconds=statistics.median(ts) if ts else None,p95_seconds=sorted(ts)[max(0,int(.95*len(ts)+.999)-1)] if ts else None)
def main():
    cases,hashes=freeze(OUT)
    profile=load_authorization_profile_v2()
    shapes,mapping=b1.shapes()
    rows=[]
    # Validation OPA only, threshold is locked before held-out evaluation.
    val=[c for c in cases if c["split"]=="val"]
    v=[]
    for c in val:
        d=opa.opa(c["raw"]); v.append((score(c,d),c["expected"]["authorized"]))
    candidates=sorted(set([0.,1.]+[s for s,_ in v]))
    threshold=max(candidates,key=lambda t:(balanced_accuracy_score([y for _,y in v],[s>=t for s,_ in v]),t))
    write(OUT/"score_calibration.json",dict(threshold=threshold,validation_n=len(v),rule="maximize balanced accuracy; ties highest threshold",equal_weight=True))
    print("SCORE_THRESHOLD",threshold,flush=True)
    test=[c for c in cases if c["split"]=="test"]
    rng=random.Random(44)
    for c in test:
        row={k:c[k] for k in ("id","group","variant","expected","integrity_witnesses")}
        raw=c["raw"]
        engines=[("mcb",lambda:opa.mcb(raw,profile)),("opa",lambda:(opa.opa(raw),None)),
                 ("shacl",lambda:b1.evaluate(raw,shapes,mapping)),("shifty",lambda:b4.validate(raw,shapes,mapping))]
        rng.shuffle(engines)
        for name,run in engines:
            start=time.perf_counter()
            try:
                d,native=run(); row[name]=dict(output=d,native=native,seconds=time.perf_counter()-start)
            except Exception as e:
                row[name]=dict(error=repr(e),seconds=time.perf_counter()-start)
        if "output" in row["opa"]:
            d=row["opa"]["output"]; v=score(c,d)
            row["score"]=dict(value=v,authorized=v>=threshold,veto_authorized=(v>=threshold and not tokens(d)))
        # Native witness availability, not comparable semantic exactness. Check authored witness strings
        # only for MCB; other adapters currently output category or package/block-level reports.
        native=row["mcb"].get("native") or {}
        expected_w=c["integrity_witnesses"]
        actual=[w for x in native.get("integrity",{}).get("deficits",[]) for w in x["witnesses"]]
        row["mcb_witness_probe"]=dict(expected=expected_w,actual=actual,
            covered=sum(any(w==a or w in a for a in actual) for w in expected_w))
        rows.append(row)
        print("FINAL_CASE",c["id"],*[f"{n}:{row[n].get('output')==c['expected']}" for n in ("mcb","opa","shacl","shifty")],flush=True)
        if any("error" in row[n] for n in ("mcb","opa","shacl","shifty")):
            print("FINAL_ERROR",json.dumps(row,default=str),flush=True)
        if len(rows)%10==0:write(OUT/"per_case.json",rows)
    write(OUT/"per_case.json",rows)
    def score_metrics(key):
        rs=[r for r in rows if "score" in r]
        return dict(n=len(rs),false_authorization=sum(r["score"][key] and not r["expected"]["authorized"] for r in rs),
                    false_refusal=sum(not r["score"][key] and r["expected"]["authorized"] for r in rs))
    summary=dict(run_id=os.getenv("GITHUB_RUN_ID"),head=os.getenv("GITHUB_SHA"),hashes=hashes,
      corpus_n=len(cases),test_n=len(rows),test_groups=len({r["group"] for r in rows}),
      test_positive=sum(not r["expected"]["authorized"] for r in rows),
      engines={n:metrics(rows,n) for n in ("mcb","opa","shacl","shifty")},
      score_threshold=threshold,score_calibrated=score_metrics("authorized"),score_veto=score_metrics("veto_authorized"),
      score_fixed_90_false_authorization=sum(r["score"]["value"]>=.9 and not r["expected"]["authorized"] for r in rows if "score" in r),
      witness_probe=dict(expected=sum(len(r["mcb_witness_probe"]["expected"]) for r in rows),
                         covered=sum(r["mcb_witness_probe"]["covered"] for r in rows)),
      scope="author-generated grouped synthetic test; no independent expert review; timing single pass, CLI includes startup; not comparable optimized engine benchmarks; native witness probe is substring coverage, not fidelity superiority")
    write(OUT/"summary.json",summary)
    print("FINAL_POLICY_SUMMARY",json.dumps(summary,sort_keys=True),flush=True)
    if any(v["errors"] for v in summary["engines"].values()): raise SystemExit(1)

if __name__=="__main__":main()
