"""Comparative restricted counterfactual sufficiency and irredundancy.
Each intervention restores a deliberately failed block and its matching attestation.
This is not arbitrary RDF repair, scientific evidence generation, or human utility.
"""
import copy
import importlib.util
import json
import os
from pathlib import Path
import random
from corpus import ROOT,generate,write
from mousebrainbench.knowledge.authorization import load_authorization_profile_v2
OUT=ROOT/"results/kais_comparative_final/counterfactual"

def module(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
opa=module("opa_pilot","experiments/kais_opa_pilot/run.py")
b1=module("b1","experiments/kais_shacl_pilot/run.py")
b4=module("b4","experiments/kais_shifty_pilot/run.py")

def setstatus(raw,n,status):
    raw["blocks"][n]["status"]=status
    for a in raw["manifest"]["attestations"]:
        if a["block_name"]==n:a["status"]=status

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    cases=generate()
    # First test parent per claim, clean starting point. Fixed choice before outputs.
    selected={}
    for c in cases:
        if c["split"]=="test" and c["variant"]=="clean":
            selected.setdefault(c["raw"]["claim"],c)
    assert len(selected)==10
    fixtures=[]
    for j,c in enumerate(selected.values()):
        clean=c["raw"]; names=clean["policy"]["required"]
        targets=names[:min(3,len(names))]
        defective=copy.deepcopy(clean)
        statuses={n:["failed","unknown","requires_review"][k%3] for k,n in enumerate(targets)}
        for n,status in statuses.items():setstatus(defective,n,status)
        fixtures.append(dict(id=c["id"],clean=clean,defective=defective,targets=targets,statuses=statuses))
    h=write(OUT/"fixtures.json",fixtures)
    profile=load_authorization_profile_v2();sh,mapping=b1.shapes()
    results=[]
    for f in fixtures:
        raw=f["defective"]
        engines={"mcb":lambda x:opa.mcb(x,profile)[0],"opa":opa.opa,
                 "shacl":lambda x:b1.evaluate(x,sh,mapping)[0],
                 "shifty":lambda x:b4.validate(x,sh,mapping)[0]}
        for name,run in engines.items():
            row=dict(id=f["id"],engine=name,oracle=sorted(f["targets"]))
            try:
                before=run(raw);reported=before["domain"]
                assert all(n in raw["blocks"] for n in reported)
                repaired=copy.deepcopy(raw)
                for n in reported:setstatus(repaired,n,"passed")
                after=run(repaired)
                necessity=[]
                for n in f["targets"]:
                    partial=copy.deepcopy(repaired);setstatus(partial,n,f["statuses"][n])
                    d=run(partial)
                    necessity.append(dict(retained=n,output=d,exact=(not d["authorized"] and d["domain"]==[n] and not d["structural"] and not d["integrity"])))
                row.update(before=before,after=after,necessity=necessity,
                    exact_set=(not before["authorized"] and sorted(reported)==sorted(f["targets"]) and not before["structural"] and not before["integrity"]),
                    sufficient=(after["authorized"] and not (after["domain"] or after["structural"] or after["integrity"])))
            except Exception as e:row.update(error=repr(e),exact_set=False,sufficient=False,necessity=[])
            results.append(row)
            print("COUNTERFACTUAL_CASE",f["id"],name,row["exact_set"],row["sufficient"],flush=True)
        write(OUT/"per_case.json",results)
    summary=dict(run_id=os.getenv("GITHUB_RUN_ID"),head=os.getenv("GITHUB_SHA"),fixture_hash=h,
        cases=len(fixtures),expected_necessity=sum(len(f["targets"]) for f in fixtures),
        engines={},scope="controlled status restoration plus matching attestation; necessary per-block interventions, not globally minimal arbitrary repairs or biological validity")
    for n in engines:
        rows=[r for r in results if r["engine"]==n]
        summary["engines"][n]=dict(exact_deficit_sets=sum(r["exact_set"] for r in rows),
            sufficient_repairs=sum(r["sufficient"] for r in rows),
            necessity_checks=sum(len(r["necessity"]) for r in rows),
            necessity_pass=sum(x["exact"] for r in rows for x in r["necessity"]),
            errors=sum("error" in r for r in rows))
    write(OUT/"summary.json",summary)
    print("FINAL_COUNTERFACTUAL_SUMMARY",json.dumps(summary,sort_keys=True),flush=True)
    if any(v["errors"] for v in summary["engines"].values()):raise SystemExit(1)
if __name__=="__main__":main()
