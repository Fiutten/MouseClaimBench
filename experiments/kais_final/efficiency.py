"""Practical matched normalized-output latency and sampled process-tree RSS.
Each engine in a separate worker; same typed packages, warm calls and sizes.
No claim of engine-optimal speed, exact memory attribution, or equal native traces.
"""
import argparse
import copy
import importlib.util
import json
import os
from pathlib import Path
import random
import statistics
import subprocess
import sys
import threading
import time
from urllib.request import Request,urlopen
import psutil
from corpus import ROOT,generate,write,digest,canon

OUT=ROOT/"results/kais_comparative_final/efficiency"
ENGINES=("mcb","opa","shacl","shifty")
SIZES=(0,25,100)
REPEATS=2
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def benchmark_cases():
    # Three claim sizes, two held-out parent lineages each, clean and mixed.
    cases=generate()
    selected=[c for c in cases if c["split"]=="test" and c["id"].startswith(("c01-","c04-","c09-")) and c["variant"] in ("clean","mixed")]
    assert len(selected)==12
    records=[]
    for size in SIZES:
        for c in selected:
            raw=copy.deepcopy(c["raw"])
            m=raw["manifest"]
            prev=m["artifacts"][0]["artifact_id"]
            for j in range(size):
                aid=f"{c['group']}-scale-{j}";h=digest(aid)
                m["artifacts"].append(dict(artifact_id=aid,declared_sha256=h,observed_sha256=h,
                    derived_from=[prev],cohorts=[aid+"-unit"],study_id=aid+"-study",data_generation_id=aid+"-gen"))
                prev=aid
            records.append(dict(id=c["id"],extra_artifacts=size,total_artifacts=len(m["artifacts"]),raw=raw,expected=c["expected"]))
    return records

def setup(engine):
    server=None
    if engine=="mcb":
        o=module("opa", "experiments/kais_opa_pilot/run.py")
        from mousebrainbench.knowledge.authorization import load_authorization_profile_v2
        p=load_authorization_profile_v2()
        fn=lambda raw:o.mcb(raw,p)[0]
    elif engine=="opa":
        policy=ROOT/"experiments/kais_opa_pilot/policy.rego"
        server=subprocess.Popen(["opa","run","--server","--addr","127.0.0.1:18182",str(policy)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        for _ in range(100):
            try:
                with urlopen("http://127.0.0.1:18182/health",timeout=1):break
            except Exception:
                if server.poll() is not None:raise RuntimeError("OPA server exited")
                time.sleep(.1)
        else:raise RuntimeError("OPA server not ready")
        def fn(raw):
            req=Request("http://127.0.0.1:18182/v1/data/mcb_pilot/decision",
                data=canon({"input":raw}).encode(),headers={"Content-Type":"application/json"})
            with urlopen(req,timeout=60) as f:return json.load(f)["result"]
    else:
        b=module("b1","experiments/kais_shacl_pilot/run.py")
        sh,mp=b.shapes()
        if engine=="shacl": fn=lambda raw:b.evaluate(raw,sh,mp)[0]
        else:
            b4=module("b4","experiments/kais_shifty_pilot/run.py")
            fn=lambda raw:b4.validate(raw,sh,mp)[0]
    return fn,server

def rss():
    me=psutil.Process()
    total=0
    for p in [me]+me.children(recursive=True):
        try: total+=p.memory_info().rss
        except (psutil.NoSuchProcess,psutil.AccessDenied):pass
    return total

def worker(engine):
    rows=benchmark_cases();start=time.perf_counter()
    fn,server=setup(engine)
    setup_seconds=time.perf_counter()-start
    baseline=rss()
    stop=threading.Event();peak=[baseline]
    def monitor():
        while not stop.wait(.02):peak[0]=max(peak[0],rss())
    thread=threading.Thread(target=monitor,daemon=True);thread.start()
    results=[]
    try:
        # First call separate. Then one untimed warm-up per size, followed by
        # two randomized passes over all 36 packages with complete outputs.
        st=time.perf_counter();d=fn(rows[0]["raw"]);first=time.perf_counter()-st
        assert d==rows[0]["expected"]
        for size in SIZES:
            r=next(x for x in rows if x["extra_artifacts"]==size)
            assert fn(r["raw"])==r["expected"]
        rng=random.Random(606)
        for repeat in range(REPEATS):
            shuffled=rows[:];rng.shuffle(shuffled)
            for r in shuffled:
                st=time.perf_counter()
                d=fn(r["raw"])
                elapsed=time.perf_counter()-st
                results.append(dict(id=r["id"],repeat=repeat,extra_artifacts=r["extra_artifacts"],
                     total_artifacts=r["total_artifacts"],seconds=elapsed,exact=d==r["expected"]))
        stop.set();thread.join()
        summary=dict(engine=engine,setup_seconds=setup_seconds,first_call_seconds=first,
             baseline_tree_rss_bytes=baseline,peak_sampled_tree_rss_bytes=peak[0],
             sample_interval_seconds=.02,n=len(results),exact=sum(r["exact"] for r in results),
             sizes={str(size):dict(n=sum(r["extra_artifacts"]==size for r in results),
                 median_seconds=statistics.median(r["seconds"] for r in results if r["extra_artifacts"]==size),
                 min_artifacts=min(r["total_artifacts"] for r in results if r["extra_artifacts"]==size),
                 max_artifacts=max(r["total_artifacts"] for r in results if r["extra_artifacts"]==size)) for size in SIZES})
        write(OUT/f"{engine}-rows.json",results);write(OUT/f"{engine}-summary.json",summary)
        print("EFFICIENCY_ENGINE",json.dumps(summary,sort_keys=True),flush=True)
        assert summary["exact"]==summary["n"]
    finally:
        stop.set()
        if thread.is_alive():thread.join()
        if server:server.terminate();server.wait(timeout=10)

def main():
    parser=argparse.ArgumentParser();parser.add_argument("--engine",choices=ENGINES)
    args=parser.parse_args();OUT.mkdir(parents=True,exist_ok=True)
    if args.engine:worker(args.engine);return
    rows=benchmark_cases()
    h=write(OUT/"benchmark_cases.json",rows)
    # Separate interpreters and no simultaneous benchmark engines on runner.
    results={}
    for name in ENGINES:
        try:
            subprocess.run([sys.executable,__file__,"--engine",name],check=True,timeout=480)
            results[name]=json.loads((OUT/f"{name}-summary.json").read_text())
        except Exception as e:results[name]={"error":repr(e)}
    summary=dict(run_id=os.getenv("GITHUB_RUN_ID"),head=os.getenv("GITHUB_SHA"),fixture_hash=h,
        engines=results,scope="single runner; two randomized passes; same normalized result, native work differs; OPA persistent HTTP; cold first call after setup; sampled summed RSS includes subprocess/shared pages; no optimal engine complexity claim")
    write(OUT/"summary.json",summary)
    print("FINAL_EFFICIENCY_SUMMARY",json.dumps(summary,sort_keys=True),flush=True)
    if any("error" in r for r in results.values()):raise SystemExit(1)
if __name__=="__main__":main()
