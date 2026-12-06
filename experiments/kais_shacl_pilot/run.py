"""Independent occurrence-aware RDF/SHACL-SPARQL development comparator.
Uses only raw inputs and the policy requirements, not MCB RDF, shapes or verdicts.
"""
import hashlib
import json
import os
from pathlib import Path
import sys
import time
from urllib.parse import quote

from rdflib import Graph, Namespace, Literal, URIRef, BNode, RDF
from rdflib.namespace import SH
from pyshacl import validate

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments" / "kais_opa_pilot"))
from run import generate  # fixture construction only, no reference engine import

P = Namespace("urn:kais-pilot:")
PACKAGE = P.package
OUT = ROOT / "results/kais_comparative_pilot/shacl_development"
FIXTURE_HASHES = {"inputs.json":"6f53a2ba686b2ce0cad9ef0746a6af1766ccc6a4470609961d38be96ae4f07ad",
                  "authored_oracle.json":"ff4f7fc0b01ca97c403787a2fd89dcfd01399c90a8696f23cf65e11e809ee6fe"}

def canon(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=True, separators=(",",":"))

def dump(name, x):
    path = OUT / name
    path.write_text(json.dumps(x,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    return hashlib.sha256(path.read_bytes()).hexdigest()

def present(v):
    if v is None:
        return False
    if isinstance(v,str):
        return bool(v.strip())
    if isinstance(v,(list,dict)):
        return len(v)>0
    return True  # includes valid zero and false

def identifier(s):
    return URIRef("urn:kais-pilot:id:"+quote(s,safe=""))

def to_graph(raw):
    g=Graph()
    g.bind("p",P)
    def add(s,p,o):
        g.add((s,P[p],o if isinstance(o,(URIRef,BNode,Literal)) else Literal(o)))
    def occurrence(kind,j):
        n=P[f"{kind}/{j}"]
        add(PACKAGE,kind,n)
        return n
    g.add((PACKAGE,RDF.type,P.Package))
    add(PACKAGE,"claim",raw["claim"])
    m=raw["manifest"]
    add(PACKAGE,"packageId",m["package_id"])
    for k in ("profile_id","profile_version","profile_hash"):
        add(PACKAGE,k,m[k])
        add(PACKAGE,"expected_"+k,raw["policy"]["identity"][k])
    for j,n in enumerate(raw["policy"]["required"]):
        r=occurrence("requirement",j)
        add(r,"name",n)
        for f in raw["policy"]["observations"][n]:
            add(r,"requiredObs",f)
    for j,(name,b) in enumerate(raw["blocks"].items()):
        x=occurrence("block",j)
        add(x,"name",name)
        add(x,"status",b["status"])
        for f in ("source","rule","rationale"):
            add(x,"raw_"+f,canon(b.get(f)))
            if present(b.get(f)):
                add(x,f,b[f])
        for k,v in b["observations"].items():
            o=BNode()
            add(x,"observation",o)
            add(o,"field",k)
            add(o,"rawValue",canon(v))
            add(o,"present",present(v))
    for j,a in enumerate(m["artifacts"]):
        x=occurrence("artifact",j)
        aid=identifier(a["artifact_id"])
        add(x,"id",aid)
        add(x,"declared",a["declared_sha256"])
        add(x,"observed",a["observed_sha256"])
        add(x,"study",a["study_id"])
        add(x,"generation",a["data_generation_id"])
        for p in a["derived_from"]:
            rid=identifier(p)
            add(x,"ref",rid)
            add(aid,"parent",rid)
        for c in a["cohorts"]:
            add(x,"cohort",c)
    for j,(n,sources) in enumerate(m["block_artifacts"]):
        x=occurrence("lineage",j)
        add(x,"referencedBlock",n)
        for a in sources:
            add(x,"ref",identifier(a))
    for j,a in enumerate(m["attestations"]):
        x=occurrence("attestation",j)
        add(x,"referencedBlock",a["block_name"])
        add(x,"status",a["status"])
        add(x,"ref",identifier(a["artifact_id"]))
    for key,kind in (("independent_artifact_pairs","independence"),
                     ("disjoint_cohort_pairs","disjointness")):
        for j,(left,right) in enumerate(m[key]):
            x=occurrence(kind,j)
            for label,v in (("left",left),("right",right)):
                add(x,label,identifier(v))
                add(x,"ref",identifier(v))
    # Occurrence nodes preserve multiplicity of artifact and lineage declarations.
    assert len(list(g.objects(PACKAGE,P.artifact))) == len(m["artifacts"])
    assert len(list(g.objects(PACKAGE,P.lineage))) == len(m["block_artifacts"])
    return g

REQ='$this p:requirement ?r . ?r p:name ?value . '
BLOCK=REQ+'$this p:block ?b . ?b p:name ?value . '
MISSING=REQ+'FILTER NOT EXISTS { $this p:block ?b . ?b p:name ?value . }'
META='FILTER(!EXISTS {?b p:source ?s} || !EXISTS {?b p:rule ?rule} || !EXISTS {?b p:rationale ?rat})'
OBS='?r p:requiredObs ?field . ?b p:status "passed" . FILTER NOT EXISTS { ?b p:observation ?o . ?o p:field ?field ; p:present true . }'
IDENTITY='$this p:profile_id ?a ; p:expected_profile_id ?b ; p:profile_version ?c ; p:expected_profile_version ?d ; p:profile_hash ?e ; p:expected_profile_hash ?f . FILTER(?a != ?b || ?c != ?d || ?e != ?f)'
BAD_STATUS='FILTER NOT EXISTS { ?b p:status ?st . FILTER(?st IN ("passed","failed","unknown","not_applicable","requires_review")) }'
PAIR='?pair p:left ?left ; p:right ?right . '
MATCH_ART='$this p:artifact ?a, ?b . ?a p:id ?left . ?b p:id ?right . '
RULES=[
("S","missing_or_invalid_package_field",IDENTITY+' BIND("package" AS ?value)'),
("S","missing_required_block",MISSING),
("S","invalid_or_missing_status",BLOCK+BAD_STATUS),
("S","missing_fact_metadata",BLOCK+META),
("S","missing_required_observation",BLOCK+OBS),
("A","unmet",MISSING),
("A","unmet",BLOCK+'?b p:status ?st . FILTER(?st != "passed")'),
("A","unmet",BLOCK+'?b p:status "passed" . '+META),
("A","unmet",BLOCK+OBS),
("I","profile_identity_mismatch",IDENTITY),
("I","duplicate_artifact_id",'$this p:artifact ?a, ?b . ?a p:id ?id . ?b p:id ?id . FILTER(?a != ?b)'),
("I","duplicate_block_lineage",'$this p:lineage ?a, ?b . ?a p:referencedBlock ?name . ?b p:referencedBlock ?name . FILTER(?a != ?b)'),
("I","artifact_hash_mismatch",'$this p:artifact ?a . ?a p:declared ?d ; p:observed ?o . FILTER(!REGEX(STR(?d), "^sha256:[0-9a-f]{64}$") || ?d != ?o)'),
("I","unknown_provenance_reference",'$this (p:artifact|p:lineage|p:attestation|p:independence|p:disjointness) ?x . ?x p:ref ?ref . FILTER NOT EXISTS { $this p:artifact ?a . ?a p:id ?ref . }'),
("I","unknown_block_reference",'$this (p:lineage|p:attestation) ?x . ?x p:referencedBlock ?name . FILTER NOT EXISTS { $this p:block ?b . ?b p:name ?name . }'),
("I","provenance_cycle",'$this p:artifact ?a . ?a p:id ?id . ?id p:parent+ ?id .'),
("I","duplicate_independent_artifact",'$this p:independence ?pair . '+PAIR+'FILTER(?left = ?right)'),
("I","duplicate_independent_artifact",'$this p:independence ?pair . '+PAIR+MATCH_ART+'?a p:declared ?h . ?b p:declared ?h .'),
("I","duplicate_independent_artifact",'$this p:independence ?pair . '+PAIR+MATCH_ART+'?a p:study ?s ; p:generation ?g . ?b p:study ?s ; p:generation ?g . FILTER(STR(?s) != "" && STR(?g) != "")'),
("I","overlapping_independent_cohorts",'$this p:disjointness ?pair . '+PAIR+'FILTER(?left = ?right)'),
("I","overlapping_independent_cohorts",'$this p:disjointness ?pair . '+PAIR+MATCH_ART+'?a p:cohort ?c . ?b p:cohort ?c .'),
("I","contradictory_attestation",'$this p:attestation ?a, ?b . ?a p:referencedBlock ?name ; p:status ?x . ?b p:referencedBlock ?name ; p:status ?y . FILTER(?x != ?y)'),
("I","attestation_block_status_mismatch",'$this p:attestation ?a ; p:block ?b . ?a p:referencedBlock ?name ; p:status ?x . ?b p:name ?name ; p:status ?y . FILTER(?x != ?y)'),
("I","missing_block_lineage",'$this p:block ?b . ?b p:name ?name . FILTER NOT EXISTS { $this p:lineage ?l . ?l p:referencedBlock ?name ; p:ref ?a . }'),
("I","missing_block_attestation",'$this p:block ?b . ?b p:name ?name . FILTER NOT EXISTS { $this p:attestation ?a . ?a p:referencedBlock ?name . }'),
]

def shapes():
    g=Graph()
    table={}
    for j,(layer,code,body) in enumerate(RULES):
        shape=P[f"shape/{j}"]
        c=BNode()
        table[shape]=(layer,code)
        g.add((shape,RDF.type,SH.NodeShape))
        g.add((shape,SH.targetNode,PACKAGE))
        g.add((shape,SH.sparql,c))
        if layer=="I":
            body += ' BIND("package" AS ?value)'
        query="PREFIX p: <urn:kais-pilot:> SELECT $this ?value WHERE { "+body+" }"
        g.add((c,SH.select,Literal(query)))
        g.add((c,SH.message,Literal(layer+"|"+code)))
    return g,table

def evaluate(raw, sh, mapping):
    data=to_graph(raw)
    conforms,report,report_text=validate(data,shacl_graph=sh,inference="none",
            abort_on_first=False,allow_infos=False,allow_warnings=False,advanced=True)
    s,a,i=set(),set(),set()
    native=[]
    for result in report.subjects(RDF.type,SH.ValidationResult):
        shape=report.value(result,SH.sourceShape)
        layer,code=mapping[shape]
        value=report.value(result,SH.value)
        if value is None:
            raise RuntimeError("Missing validation witness in independent SHACL report")
        v=str(value)
        native.append(dict(layer=layer,code=code,witness=v,shape=str(shape)))
        if layer=="S": s.add(code+"|"+v)
        elif layer=="A": a.add(v)
        else: i.add(code)
    decision=dict(structural=sorted(s),domain=sorted(a),integrity=sorted(i),
                  authorized=not (s or a or i))
    if bool(conforms)!=decision["authorized"]:
        raise RuntimeError("SHACL report/conformance mismatch")
    return decision,native

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    cases=generate()
    ih=dump("inputs.json",[{"id":c["id"],"input":c["input"]} for c in cases])
    lh=dump("authored_oracle.json",[{k:c[k] for k in ("id","expected","rationale","boundary")} for c in cases])
    assert {"inputs.json":ih,"authored_oracle.json":lh} == FIXTURE_HASHES, "Input/label drift"
    sh,mapping=shapes()
    sh.serialize(destination=str(OUT/"independent_shapes.ttl"),format="turtle")
    rows=[]
    for c in cases:
        row=dict(id=c["id"],expected=c["expected"],boundary=c["boundary"])
        start=time.perf_counter()
        try:
            decision,native=evaluate(c["input"],sh,mapping)
            row.update(output=decision,native=native,exact=decision==c["expected"])
        except Exception as e:
            row.update(error=repr(e),exact=False)
        row["seconds"]=time.perf_counter()-start
        rows.append(row)
        dump("per_case.json",rows)
        print("SHACL_CASE",c["id"],row["exact"],flush=True)
        if not row["exact"]:
            print("SHACL_MISMATCH",canon(row),flush=True)
    dev=[r for r in rows if not r["boundary"]]
    trust=[r for r in rows if r["boundary"]]
    def metrics(subset):
        return dict(n=len(subset),exact=sum(r["exact"] for r in subset),
          errors=sum("error" in r for r in subset),authorized=sum(r.get("output",{}).get("authorized",False) for r in subset),
          false_authorization=sum(not r["expected"]["authorized"] and r.get("output",{}).get("authorized",False) for r in subset),
          false_refusal=sum(r["expected"]["authorized"] and r.get("output",{}).get("authorized") is False for r in subset))
    summary=dict(run_id=os.getenv("GITHUB_RUN_ID"),head=os.getenv("GITHUB_SHA"),fixture_hashes=FIXTURE_HASHES,
        rules=len(RULES),development=metrics(dev),trust_boundary=metrics(trust),
        integrity_categories=sorted({code for layer,code,body in RULES if layer=="I"}),
        status="development-only independent RDF representation and policy; shared pySHACL engine with MCB structural gate",
        scope="normalized structural category/block, domain block, integrity category; no artifact-level witness equivalence or performance claim")
    dump("summary.json",summary)
    print("SHACL_SUMMARY",canon(summary),flush=True)
    if not all(r["exact"] for r in rows):
        raise SystemExit(1)

if __name__=="__main__":
    main()
