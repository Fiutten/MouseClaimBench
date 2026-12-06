"""Shifty release-pinned validation against exactly the B1 RDF and shapes.
Reports validation outcomes only; SPARQL evidence/repair opacity is documented upstream.
"""
import hashlib
import importlib.metadata
import importlib.util
import json
import os
from pathlib import Path
import time
import sys
import shifty
from rdflib import RDF
from rdflib.namespace import SH

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location("independent_shacl",ROOT/"experiments/kais_shacl_pilot/run.py")
b1=importlib.util.module_from_spec(spec)
spec.loader.exec_module(b1)
OUT=ROOT/"results/kais_comparative_pilot/shifty_development"

def dump(name,obj):
    path=OUT/name
    path.write_text(json.dumps(obj,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    return hashlib.sha256(path.read_bytes()).hexdigest()

def validate(raw,sh,mapping):
    g=b1.to_graph(raw)
    conforms,report,text=shifty.validate(g,sh,on_unsupported="error")
    s,a,i=set(),set(),set()
    native=[]
    for result in report.subjects(RDF.type,SH.ValidationResult):
        shape=report.value(result,SH.sourceShape)
        layer,code=mapping[shape]
        val=report.value(result,SH.value)
        if val is None:
            raise RuntimeError("Shifty report has no sh:value for "+str(shape))
        v=str(val)
        native.append(dict(layer=layer,code=code,witness=v,shape=str(shape)))
        if layer=="S": s.add(code+"|"+v)
        elif layer=="A": a.add(v)
        else: i.add(code)
    d=dict(structural=sorted(s),domain=sorted(a),integrity=sorted(i),authorized=not(s or a or i))
    if bool(conforms)!=d["authorized"]:
        raise RuntimeError("Shifty report/conformance mismatch")
    return d,native

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    # Exact upstream README minCount example, separate from comparison.
    shapes="""@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix ex: <http://example.org/> .
ex:PersonShape a sh:NodeShape ; sh:targetClass ex:Person ;
sh:property [ sh:path ex:name ; sh:minCount 1 ] ."""
    data="""@prefix ex: <http://example.org/> .
ex:alice a ex:Person ; ex:name "Alice" .
ex:bob a ex:Person ."""
    demo=shifty.validate_algebra(data,shapes,on_unsupported="error")
    assert not demo.conforms and len(demo.violations)==1
    print("SHIFTY_README_SMOKE passed",flush=True)
    cases=b1.generate()
    hashes={"inputs.json":dump("inputs.json",[{"id":c["id"],"input":c["input"]} for c in cases]),
      "authored_oracle.json":dump("authored_oracle.json",[{k:c[k] for k in ("id","expected","rationale","boundary")} for c in cases])}
    assert hashes==b1.FIXTURE_HASHES
    sh,mapping=b1.shapes()
    sh.serialize(destination=str(OUT/"shared_shapes.ttl"),format="turtle")
    rows=[]
    for c in cases:
        row=dict(id=c["id"],expected=c["expected"],boundary=c["boundary"])
        start=time.perf_counter()
        try:
            d,native=validate(c["input"],sh,mapping)
            row.update(output=d,native=native,exact=d==c["expected"])
        except Exception as e:
            row.update(error=repr(e),exact=False)
        row["seconds"]=time.perf_counter()-start
        rows.append(row)
        dump("per_case.json",rows)
        print("SHIFTY_CASE",c["id"],row["exact"],flush=True)
        if not row["exact"]:
            print("SHIFTY_MISMATCH",json.dumps(row,sort_keys=True),flush=True)
    def metrics(subset):
        return dict(n=len(subset),exact=sum(r["exact"] for r in subset),
          errors=sum("error" in r for r in subset),authorized=sum(r.get("output",{}).get("authorized",False) for r in subset),
          false_authorization=sum(not r["expected"]["authorized"] and r.get("output",{}).get("authorized",False) for r in subset),
          false_refusal=sum(r["expected"]["authorized"] and r.get("output",{}).get("authorized") is False for r in subset))
    summary=dict(run_id=os.getenv("GITHUB_RUN_ID"),head=os.getenv("GITHUB_SHA"),fixture_hashes=hashes,
      shifty=importlib.metadata.version("pyshifty"),upstream_commit="84bd22183c33481a1d36fcf2ab68390986a5be7c",
      upstream_demo_pass=True,shared_rules=len(mapping),development=metrics([r for r in rows if not r["boundary"]]),
      trust_boundary=metrics([r for r in rows if r["boundary"]]),
      scope="same B1 shapes and raw RDF representation, different engine; no evidence-witness/repair or performance claim")
    dump("summary.json",summary)
    print("SHIFTY_SUMMARY",json.dumps(summary,sort_keys=True),flush=True)
    if not all(r["exact"] for r in rows):
        raise SystemExit(1)

if __name__=="__main__":
    main()
