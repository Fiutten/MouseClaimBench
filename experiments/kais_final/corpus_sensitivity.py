"""New specification-derived synthetic corpus, not human-adjudicated or biological truth.
No historical generators or reference outputs. Parent groups never cross partitions.
"""
import copy
import hashlib
import json
from pathlib import Path
import random
import yaml

ROOT=Path(__file__).resolve().parents[2]
PROFILE=ROOT/"mousebrainbench/knowledge/profiles/mouse_brain_claims_v2.yaml"
SEED=6120627
CODES=[
"profile_identity_mismatch","duplicate_artifact_id","duplicate_block_lineage",
"artifact_hash_mismatch","unknown_provenance_reference","provenance_cycle",
"duplicate_independent_artifact","overlapping_independent_cohorts",
"contradictory_attestation","attestation_block_status_mismatch",
"unknown_block_reference","missing_block_lineage","missing_block_attestation"]

def canon(x):
    return json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(",",":"))
def digest(x):
    return "sha256:"+hashlib.sha256(x.encode()).hexdigest()
def write(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,sort_keys=True,indent=2)+"\n")
    return hashlib.sha256(path.read_bytes()).hexdigest()

def generate():
    src=PROFILE.read_text()
    profile=yaml.safe_load(src)
    ident=dict(profile_id=profile["profile_id"],profile_version=profile["version"],profile_hash=digest(src))
    specs={b["id"]:b["required_observations_when_passed"] for b in profile["evidence_blocks"]}
    rng=random.Random(SEED)
    cases=[]
    def add(group,part,variant,raw,s=(),a=(),i=(),w=(),reason=""):
        e=dict(structural=sorted(set(s)),domain=sorted(set(a)),integrity=sorted(set(i)),
               authorized=not(s or a or i))
        cases.append(dict(id=group+"/"+variant,group=group,split=part,variant=variant,
                          raw=copy.deepcopy(raw),expected=e,integrity_witnesses=list(w),reason=reason))
    for ci,claim in enumerate(profile["claims"]):
        names=claim["required_blocks"]
        order=list(range(10)); rng.shuffle(order)
        split={k:"train" if rank<6 else "val" if rank<8 else "test" for rank,k in enumerate(order)}
        for j in range(10):
            group=f"sensitivity-c{ci:02d}-p{j:02d}"
            part=split[j]
            n=names[(j+ci)%len(names)]
            blocks={}
            for name in names:
                blocks[name]=dict(name=name,status="passed",source="source "+group,rule="declared rule",
                    rationale="synthetic observation presence",
                    observations={f:rng.choice([0,False,1,"recorded",[0],{"n":0}]) for f in specs[name]})
            arts=[]
            # Multiple independent declared sources; acyclic extra provenance.
            for k in range(len(names)+2+rng.randrange(4)):
                aid=f"{group}-a{k}"
                h=digest(aid)
                parents=[arts[rng.randrange(k)]["artifact_id"]] if k and rng.random()<.35 else []
                arts.append(dict(artifact_id=aid,declared_sha256=h,observed_sha256=h,derived_from=parents,
                                 cohorts=[f"{group}-unit{k}"],study_id=f"{group}-study{k}",
                                 data_generation_id=f"{group}-generation{k}"))
            m=dict(package_id=group,**ident,artifacts=arts,
                block_artifacts=[[name,[arts[k]["artifact_id"]]] for k,name in enumerate(names)],
                attestations=[dict(block_name=name,status="passed",artifact_id=arts[k]["artifact_id"]) for k,name in enumerate(names)],
                independent_artifact_pairs=[],disjoint_cohort_pairs=[])
            # Unused artifact pair avoids confounding block mutations; clean comparisons declared.
            pair=[arts[-2]["artifact_id"],arts[-1]["artifact_id"]]
            m["independent_artifact_pairs"]=[pair[:]]
            m["disjoint_cohort_pairs"]=[pair[:]]
            raw=dict(claim=claim["id"],policy=dict(identity=ident,required=names,
                    observations={name:specs[name] for name in names}),blocks=blocks,manifest=m)
            add(group,part,"clean",raw,reason="All obligations supplied, declared passed, consistent provenance.")
            d=copy.deepcopy(raw)
            # Benign, structurally unusual extra occurrence and valid extra lineage source.
            extra=copy.deepcopy(d["manifest"]["artifacts"][-1])
            extra["artifact_id"]=group+"-rare"; extra["declared_sha256"]=extra["observed_sha256"]=digest(extra["artifact_id"])
            extra["derived_from"]=[d["manifest"]["artifacts"][0]["artifact_id"]]
            d["manifest"]["artifacts"].append(extra)
            d["manifest"]["block_artifacts"][0][1].append(extra["artifact_id"])
            add(group,part,"rare-valid",d,reason="Extra distinct source and lineage is allowed.")
            d=copy.deepcopy(raw); status=["unknown","failed","not_applicable","requires_review"][j%4]
            d["blocks"][n]["status"]=status
            next(x for x in d["manifest"]["attestations"] if x["block_name"]==n)["status"]=status
            add(group,part,"nonpass",d,a=[n],reason="Matched nonpassing status, structural presence retained.")
            d=copy.deepcopy(raw); field=specs[n][(ci+j)%len(specs[n])]
            d["blocks"][n]["observations"][field]=[None," ",[],{}][j%4]
            add(group,part,"missing-observation",d,s=["missing_required_observation|"+n],a=[n],
                reason="Passed declaration with nonpresent required observation.")
            for variant,code_idx in (("integrity-a",(ci*10+j)%13),("integrity-b",(ci*10+j+7)%13)):
                d=copy.deepcopy(raw); m=d["manifest"]; x,y=m["artifacts"][-2:]
                aid,bid=x["artifact_id"],y["artifact_id"]; s=[]; code=CODES[code_idx]; i=[code]; w=[]
                if code_idx==0:
                    m["profile_hash"]=digest("different profile")
                    s=["missing_or_invalid_package_field|package"]
                    w=[m["profile_hash"]]
                elif code_idx==1:
                    m["artifacts"].append(copy.deepcopy(x)); w=[aid]
                elif code_idx==2:
                    m["block_artifacts"].append(copy.deepcopy(m["block_artifacts"][names.index(n)])); w=[n]
                elif code_idx==3:
                    x["observed_sha256"]=digest("other-"+aid); w=[aid]
                elif code_idx==4:
                    missing=group+"-missing"; x["derived_from"]=[missing]; w=[missing]
                elif code_idx==5:
                    x["derived_from"]=[bid]; y["derived_from"]=[aid]; w=[aid,bid]
                elif code_idx==6:
                    if j%2: y["study_id"],y["data_generation_id"]=x["study_id"],x["data_generation_id"]
                    else: y["declared_sha256"]=y["observed_sha256"]=x["declared_sha256"]
                    w=[aid,bid]
                elif code_idx==7:
                    y["cohorts"]=x["cohorts"][:]; w=[aid,bid]
                elif code_idx==8:
                    att=copy.deepcopy(next(t for t in m["attestations"] if t["block_name"]==n))
                    att["status"]="failed"; m["attestations"].append(att)
                    i.append("attestation_block_status_mismatch"); w=[n]
                elif code_idx==9:
                    next(t for t in m["attestations"] if t["block_name"]==n)["status"]="failed"; w=[n]
                elif code_idx==10:
                    unknown=group+"-unknown-block"; m["block_artifacts"].append([unknown,[aid]]); w=[unknown]
                elif code_idx==11:
                    m["block_artifacts"]=[r for r in m["block_artifacts"] if r[0]!=n]; w=[n]
                else:
                    m["attestations"]=[r for r in m["attestations"] if r["block_name"]!=n]; w=[n]
                add(group,part,variant,d,s=s,i=i,w=w,reason="Explicit mutation "+code)
            d=copy.deepcopy(raw)
            d["blocks"][n]["rationale"]=" "
            d["manifest"]["artifacts"][-1]["observed_sha256"]=digest("tampered "+group)
            bad=d["manifest"]["artifacts"][-1]["artifact_id"]
            add(group,part,"mixed",d,s=["missing_fact_metadata|"+n],a=[n],i=["artifact_hash_mismatch"],w=[bad],
                reason="Two independent defects across all three layers.")
    assert len(cases)==700 and len({c["id"] for c in cases})==700
    assert all(len({c["split"] for c in cases if c["group"]==g})==1 for g in {c["group"] for c in cases})
    # Sensitivity cohort reports category coverage without resampling or filtering labels.
    # Identical typed raw packages cannot cross split. Semantic graph collisions separately audited.
    seen={}
    for c in cases:
        key=canon(c["raw"])
        if key in seen: assert seen[key]==c["split"]
        seen[key]=c["split"]
    return cases

def freeze(out):
    cases=generate()
    x=[{k:c[k] for k in ("id","group","split","raw")} for c in cases]
    y=[{k:c[k] for k in ("id","group","split","variant","expected","integrity_witnesses","reason")} for c in cases]
    hashes={"inputs.json":write(out/"inputs.json",x),"oracle.json":write(out/"oracle.json",y)}
    print("CORPUS_FREEZE",json.dumps(hashes,sort_keys=True),flush=True)
    return cases,hashes

if __name__=="__main__":
    import sys
    freeze(Path(sys.argv[1]))
