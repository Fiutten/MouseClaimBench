"""Verify original GitHub Actions archives; compute descriptive group bootstrap.
No external packages, no execution of code in archived artifacts.
"""
import hashlib
import json
import math
import os
from pathlib import Path
import random
import statistics
import subprocess
from collections import defaultdict
from zipfile import ZipFile

ROOT=Path("results/kais_comparative_final")
DEST=ROOT/"raw_archives"
SUM=ROOT/"observed"
def write(p,x):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(x,indent=2,sort_keys=True)+"\n")
def read_member(z,suffix):
    ns=[n for n in z.namelist() if n==suffix or n.endswith("/"+suffix)]
    assert len(ns)==1,(suffix,ns)
    return json.loads(z.read(ns[0]))
def auc_ap(rows):
    by=defaultdict(lambda:[0,0])
    for r in rows:by[r["score"]][r["label"]]+=1
    pos=sum(v[1] for v in by.values());neg=sum(v[0] for v in by.values())
    assert pos and neg
    u=0.;lower=0
    for s,(n,p) in sorted(by.items()):
        u+=p*(lower+n*.5);lower+=n
    cum_p=cum_n=0;ap=0.
    for s,(n,p) in sorted(by.items(),reverse=True):
        cum_p+=p;cum_n+=n;ap+=(p/pos)*(cum_p/(cum_p+cum_n))
    sens=sum(r["label"]==1 and r["prediction"]==1 for r in rows)/pos
    spec=sum(r["label"]==0 and r["prediction"]==0 for r in rows)/neg
    return dict(auc=u/(pos*neg),ap=ap,balanced_accuracy=(sens+spec)/2)
def pct(x,p):
    z=sorted(x);i=(len(z)-1)*p;lo=math.floor(i);hi=math.ceil(i)
    return z[lo]+(z[hi]-z[lo])*(i-lo)
def boot(preds):
    seeds=sorted({r["seed"] for r in preds})
    assert seeds==[3407,3408,3409]
    by={}
    for seed in seeds:
        g=defaultdict(list)
        for r in preds:
            if r["seed"]==seed:g[r["group"]].append(r)
        by[seed]=g
    groups=sorted(by[seeds[0]])
    assert len(groups)==20 and all(set(x)==set(groups) for x in by.values())
    assert all(len(rs)==7 for x in by.values() for rs in x.values())
    observed={s:auc_ap([r for rs in by[s].values() for r in rs]) for s in seeds}
    rng=random.Random(6062026)
    b={k:[] for k in ("auc","ap","balanced_accuracy")}
    for _ in range(1000):
        sampled=rng.choices(groups,k=len(groups))
        ms=[auc_ap([r for g in sampled for r in by[s][g]]) for s in seeds]
        for k in b:b[k].append(statistics.mean(m[k] for m in ms))
    return dict(n_groups=len(groups),n_bootstrap=1000,seeds=seeds,per_seed=observed,
        metrics={k:dict(mean=statistics.mean(m[k] for m in observed.values()),
            seed_sd=statistics.stdev(m[k] for m in observed.values()),
            group_bootstrap_95=[pct(v,.025),pct(v,.975)]) for k,v in b.items()},
        scope="descriptive percentile intervals resampling held-out parent groups jointly across fixed fitted seeds; conditional on synthetic corpus/model selection, not biological generalization")
def main():
    assert os.environ["GITHUB_REPOSITORY"]=="Fiutten/MouseClaimBench"
    assert os.environ["GITHUB_REF"]=="refs/heads/work/kais-comparative-audit-20261206"
    entries=json.loads((ROOT/"artifact_manifest.json").read_text())
    DEST.mkdir(parents=True,exist_ok=True);SUM.mkdir(parents=True,exist_ok=True)
    summaries={};preds={"initial":[],"sensitivity":[]}
    for e in entries:
        path=DEST/e["archive"]
        subprocess.run(["curl","-fsSL","--retry","3","-H","Authorization: Bearer "+os.environ["GH_TOKEN"],
          "-H","Accept: application/vnd.github+json",
          "https://api.github.com/repos/Fiutten/MouseClaimBench/actions/artifacts/"+str(e["artifact_id"])+"/zip",
          "-o",str(path)],check=True)
        b=path.read_bytes()
        assert len(b)==e["bytes"] and hashlib.sha256(b).hexdigest()==e["sha256"]
        with ZipFile(path) as z:
            assert z.testzip() is None
            assert len(z.namelist())==len(set(z.namelist()))
            assert all(not Path(n).is_absolute() and ".." not in Path(n).parts for n in z.namelist())
            s=read_member(z,"summary.json")
            assert str(s["run_id"])==str(e["run_id"])
            summaries[e["name"]]=s
            write(SUM/(e["name"]+".json"),s)
            if "final-graph-" in e["name"]:preds["initial"].extend(read_member(z,"predictions.json"))
            if "final-sensitivity-" in e["name"]:
                for row in read_member(z,"predictions.json"):
                    assert row.get("seed",s["seed"])==s["seed"]
                    preds["sensitivity"].append(dict(row,seed=s["seed"]))
        print("FINAL_ARCHIVE_VERIFIED",path,e["sha256"],e["bytes"],flush=True)
    # Exact same initial inputs and oracle in all applicable experiments.
    primary=[s for name,s in summaries.items() if any(k in name for k in ("final-policy-","final-graph-","final-witness-"))]
    assert len(primary)==4 and len({json.dumps(s["hashes"],sort_keys=True) for s in primary})==1
    sens=[s for name,s in summaries.items() if "final-sensitivity-" in name]
    assert len(sens)==3 and len({json.dumps(s["hashes"],sort_keys=True) for s in sens})==1
    assert sens[0]["hashes"]!=primary[0]["hashes"]
    intervals={k:boot(v) for k,v in preds.items()}
    for k,s in (("initial",next(s for n,s in summaries.items() if "final-graph-" in n)),):
        for m,source in (("auc","test_auc"),("ap","test_ap"),("balanced_accuracy","balanced_accuracy")):
            assert abs(intervals[k]["metrics"][m]["mean"]-s["mean"][source])<1e-9
    for s in sens:
        seed=s["seed"]
        for m,source in (("auc","test_auc"),("ap","test_ap"),("balanced_accuracy","balanced_accuracy")):
            assert abs(intervals["sensitivity"]["per_seed"][seed][m]-s[source])<1e-9
    write(SUM/"graph_group_bootstrap.json",intervals)
    print("FINAL_GRAPH_BOOTSTRAP",json.dumps(intervals,sort_keys=True),flush=True)
if __name__=="__main__":main()
