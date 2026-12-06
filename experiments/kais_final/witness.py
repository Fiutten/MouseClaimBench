"""Matched input-identifier witness recall and practical API latency.
No assertion of full explanation equivalence. Stronger independent adapters.
"""
import importlib.util
import json
import os
from pathlib import Path
import random
import re
import statistics
import subprocess
import sys
import time
from urllib.parse import unquote
from urllib.request import Request,urlopen
from rdflib import Graph,Literal,BNode,RDF
from rdflib.namespace import SH
from pyshacl import validate
import shifty
from corpus import ROOT,freeze,write,canon
from mousebrainbench.knowledge.authorization import load_authorization_profile_v2

OUT=ROOT/"results/kais_comparative_final/witness"
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
opa=module("opa", "experiments/kais_opa_pilot/run.py")
b1=module("b1", "experiments/kais_shacl_pilot/run.py")
P=b1.P
TARGET=b1.PACKAGE
# Projection selected by each integrity rule, not from canonical outputs.
# Rule order pinned to B1 source. Each match returns affected input identifiers.
PROJECTIONS=[
"?e", "?id", "?name", "?aid", "?ref", "?name", "?id",
'CONCAT(STR(?left),"|",STR(?right))',
'CONCAT(STR(?left),"|",STR(?right))',
'CONCAT(STR(?left),"|",STR(?right))',
'CONCAT(STR(?left),"|",STR(?right))',
'CONCAT(STR(?left),"|",STR(?right))',
"?name","?name","?name","?name"]
def richer_shapes():
    g=Graph();mapping={}
    i=0
    for layer,code,body in b1.RULES:
        if layer!="I":continue
        expr=PROJECTIONS[i]
        if code=="artifact_hash_mismatch":body+=" ?a p:id ?aid . "
        shape=P[f"rich/{i}"];c=BNode();i+=1
        g.add((shape,RDF.type,SH.NodeShape));g.add((shape,SH.targetNode,TARGET))
        g.add((shape,SH.sparql,c));g.add((c,SH.message,Literal(code)))
        g.add((c,SH.select,Literal("PREFIX p: <urn:kais-pilot:> SELECT $this ?value WHERE { "+body+" BIND("+expr+" AS ?value) }")))
        mapping[shape]=code
    assert i==len(PROJECTIONS)
    return g,mapping
def unpack(v):
    return [unquote(x.removeprefix("urn:kais-pilot:id:")) for x in str(v).split("|")]
def rdf_witness(raw,sh,mapping,engine):
    g=b1.to_graph(raw)
    if engine=="shacl": conforms,report,_=validate(g,shacl_graph=sh,inference="none",advanced=True)
    else: conforms,report,_=shifty.validate(g,sh,on_unsupported="error")
    out=set()
    for r in report.subjects(RDF.type,SH.ValidationResult):
        code=mapping[report.value(r,SH.sourceShape)]
        value=report.value(r,SH.value)
        if value is None:raise RuntimeError("no SHACL witness")
        out.update((code,x) for x in unpack(value))
    assert bool(conforms)==(not out)
    return sorted(out)
def mcb_witness(raw,profile):
    _,native=opa.mcb(raw,profile)
    return sorted({(x["code"],w) for x in native["integrity"]["deficits"] for w in x["witnesses"]})
def request(raw):
    req=Request("http://127.0.0.1:18181/v1/data/mcb_pilot/with_witnesses",
        data=canon({"input":raw}).encode(),headers={"Content-Type":"application/json"})
    with urlopen(req,timeout=60) as f:return json.load(f)["result"]
def hit(t,w):
    return bool(re.search(r"(?<![A-Za-z0-9_-])"+re.escape(t)+r"(?![A-Za-z0-9_-])",w))
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    cases,hashes=freeze(OUT)
    profile=load_authorization_profile_v2()
    sh,mapping=richer_shapes();sh.serialize(destination=str(OUT/"witness_shapes.ttl"),format="turtle")
    policy=ROOT/"experiments/kais_opa_pilot/policy.rego"
    rich=Path(__file__).with_name("witness.rego")
    subprocess.run(["opa","check","--strict",str(policy),str(rich)],check=True)
    server=subprocess.Popen(["opa","run","--server","--addr","127.0.0.1:18181",
           str(policy),str(rich)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for j in range(100):
            try:
                with urlopen("http://127.0.0.1:18181/health",timeout=1):break
            except Exception:
                if server.poll() is not None:raise RuntimeError("OPA server exited")
                time.sleep(.1)
        else:raise RuntimeError("OPA server not ready")
        rows=[];rng=random.Random(610)
        subset=[c for c in cases if c["split"]=="test" and c["variant"] in ("integrity-a","integrity-b","mixed")]
        for c in subset:
            raw=c["raw"]
            # The mutation oracle names affected entities; for multi-category case
            # same affected block applies to both contradiction and mismatch.
            targets={(code,w) for code in c["expected"]["integrity"] for w in c["integrity_witnesses"]}
            row=dict(id=c["id"],group=c["group"],targets=sorted(targets))
            engines=[("mcb",lambda:mcb_witness(raw,profile)),
              ("opa",lambda:request(raw)["witnesses"]),
              ("shacl",lambda:rdf_witness(raw,sh,mapping,"shacl")),
              ("shifty",lambda:rdf_witness(raw,sh,mapping,"shifty"))]
            rng.shuffle(engines)
            for name,run in engines:
                try:
                    native=run()
                    # Two extra measurements after initial call, on identical case.
                    times=[]
                    for _ in range(2):
                        st=time.perf_counter();repeat=run();times.append(time.perf_counter()-st)
                        assert sorted(map(tuple,native))==sorted(map(tuple,repeat))
                    found=sum(any(code==a and hit(w,b) for a,b in native) for code,w in targets)
                    row[name]=dict(witnesses=native,target_hits=found,targets=len(targets),
                        seconds=times,category_exact={x[0] for x in native}==set(c["expected"]["integrity"]))
                except Exception as e:row[name]=dict(error=repr(e),target_hits=0,targets=len(targets),seconds=[],category_exact=False)
            rows.append(row)
            print("WITNESS_CASE",c["id"],*[f"{n}:{row[n]['target_hits']}/{len(targets)}" for n in ("mcb","opa","shacl","shifty")],flush=True)
            if any("error" in row[n] for n in ("mcb","opa","shacl","shifty")):print("WITNESS_ERROR",json.dumps(row),flush=True)
            if len(rows)%10==0:write(OUT/"per_case.json",rows)
        write(OUT/"per_case.json",rows)
        summary=dict(run_id=os.getenv("GITHUB_RUN_ID"),head=os.getenv("GITHUB_SHA"),hashes=hashes,n=len(rows),
          engines={},scope="affected entity target recall on authored integrity mutations; not complete proof/repair correctness; target set not exhaustive; timings include different output contracts (MCB all gates, OPA all gates, RDF engines integrity-only) so no speed ranking")
        for n in ("mcb","opa","shacl","shifty"):
            ts=[t for r in rows for t in r[n]["seconds"]]
            summary["engines"][n]=dict(target_hits=sum(r[n]["target_hits"] for r in rows),
               targets=sum(r[n]["targets"] for r in rows),category_exact=sum(r[n]["category_exact"] for r in rows),
               errors=sum("error" in r[n] for r in rows),repeated_calls=len(ts),
               median_seconds=statistics.median(ts) if ts else None)
        write(OUT/"summary.json",summary)
        print("FINAL_WITNESS_SUMMARY",json.dumps(summary,sort_keys=True),flush=True)
        if any(v["errors"] for v in summary["engines"].values()):raise SystemExit(1)
    finally:
        server.terminate()
        server.wait(timeout=10)
if __name__=="__main__":main()
