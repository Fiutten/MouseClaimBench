"""Development-only 30 packages + 4 trust controls + 8 truth-table rows.
No historical generators or implementation outputs are used to construct labels.
Labels are authored specification expectations, not independent scientific judgments.
"""
from __future__ import annotations
import copy
import hashlib
import itertools
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time

import yaml

ROOT = Path(__file__).resolve().parents[2]
POLICY = Path(__file__).with_name("policy.rego")
OUT = ROOT / "results" / "kais_comparative_pilot" / "opa_development"
PROFILE = ROOT / "mousebrainbench/knowledge/profiles/mouse_brain_claims_v2.yaml"

def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=True, separators=(",", ":"))

def digest(s):
    return "sha256:" + hashlib.sha256(s.encode("utf-8")).hexdigest()

def write(name, obj):
    (OUT / name).write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n", encoding="utf-8")

def expected(s=(), a=(), i=()):
    return {"structural": sorted(s), "domain": sorted(a), "integrity": sorted(i),
            "authorized": not (s or a or i)}

def pristine(profile, claim, specs, identity):
    # All observations are synthetic presence fixtures, not scientific measurements.
    names = claim["required_blocks"]
    blocks = {n: dict(name=n, status="passed", source="fixture source",
                      rule="fixture rule", rationale="synthetic control",
                      observations={f: 0 if j % 3 == 0 else False if j % 3 == 1
                                    else "synthetic" for j, f in enumerate(specs[n])})
              for n in names}
    arts = []
    for j in range(max(2, len(names))):
        aid = "artifact-" + str(j)
        h = digest(claim["id"] + "/" + aid)
        arts.append(dict(artifact_id=aid, declared_sha256=h, observed_sha256=h,
                         derived_from=[], cohorts=["cohort-" + str(j)],
                         study_id="study-" + str(j), data_generation_id="generation"))
    man = dict(package_id="fixture-" + claim["id"], **identity, artifacts=arts,
               block_artifacts=[[n, [arts[j]["artifact_id"]]] for j, n in enumerate(names)],
               attestations=[dict(block_name=n, status="passed", artifact_id=arts[j]["artifact_id"])
                             for j, n in enumerate(names)],
               independent_artifact_pairs=[], disjoint_cohort_pairs=[])
    return dict(claim=claim["id"], policy=dict(identity=identity, required=names,
                observations={n: specs[n] for n in names}), blocks=blocks, manifest=man)

def generate():
    src = PROFILE.read_text(encoding="utf-8")
    profile = yaml.safe_load(src)
    ident = dict(profile_id=profile["profile_id"], profile_version=profile["version"],
                 profile_hash=digest(src))
    specs = {b["id"]: b["required_observations_when_passed"] for b in profile["evidence_blocks"]}
    cases = []
    def add(cid, raw, exp, rationale, boundary=False):
        cases.append(dict(id=cid, input=copy.deepcopy(raw), expected=exp,
                          rationale=rationale, boundary=boundary))
    for j, claim in enumerate(profile["claims"]):
        base = pristine(profile, claim, specs, ident)
        n = claim["required_blocks"][0]
        add(f"{j:02d}-clean", base, expected(), "All declared requirements and integrity relations present.")
        d = copy.deepcopy(base)
        # One controlled domain/structural defect for each claim.
        if j in (0, 1, 2, 3, 8, 9):
            status = ["failed", "unknown", "requires_review", "not_applicable"][j % 4]
            d["blocks"][n]["status"] = status
            d["manifest"]["attestations"][0]["status"] = status
            exp = expected(a=[n])
            rationale = "Non-passing declared block, matching attestation; structure remains valid."
        elif j == 4:
            del d["blocks"][n]
            d["manifest"]["block_artifacts"].pop(0)
            d["manifest"]["attestations"].pop(0)
            exp = expected(s=["missing_required_block|" + n], a=[n])
            rationale = "Required block absent; remove its references, so no integrity defect."
        elif j == 5:
            d["blocks"][n]["observations"][specs[n][0]] = None
            exp = expected(s=["missing_required_observation|" + n], a=[n])
            rationale = "Passed block lacks a nonempty mandatory observation."
        elif j == 6:
            d["blocks"][n]["source"] = " "
            exp = expected(s=["missing_fact_metadata|" + n], a=[n])
            rationale = "Passed block has blank source."
        else:
            d["blocks"][n]["observations"][specs[n][0]] = []
            d["blocks"][n]["rationale"] = ""
            exp = expected(s=["missing_fact_metadata|" + n, "missing_required_observation|" + n], a=[n])
            rationale = "Simultaneous missing observation and metadata on passed block."
        add(f"{j:02d}-domain", d, exp, rationale)
        d = copy.deepcopy(base)
        m = d["manifest"]
        a, b = m["artifacts"][:2]
        s = []
        if j == 0:
            m["profile_version"] = "different-profile"
            i = ["profile_identity_mismatch"]
            s = ["missing_or_invalid_package_field|package"]
        elif j == 1:
            m["artifacts"].append(copy.deepcopy(a))
            i = ["duplicate_artifact_id"]
        elif j == 2:
            m["block_artifacts"].append(copy.deepcopy(m["block_artifacts"][0]))
            i = ["duplicate_block_lineage"]
        elif j == 3:
            a["observed_sha256"] = digest("different-content")
            i = ["artifact_hash_mismatch"]
        elif j == 4:
            a["derived_from"] = ["absent-artifact"]
            m["block_artifacts"].append(["absent-block", [a["artifact_id"]]])
            i = ["unknown_provenance_reference", "unknown_block_reference"]
        elif j == 5:
            a["derived_from"] = [b["artifact_id"]]
            b["derived_from"] = [a["artifact_id"]]
            i = ["provenance_cycle"]
        elif j == 6:
            b["declared_sha256"] = b["observed_sha256"] = a["declared_sha256"]
            b["cohorts"] = a["cohorts"][:]
            pair = [a["artifact_id"], b["artifact_id"]]
            m["independent_artifact_pairs"] = [pair]
            m["disjoint_cohort_pairs"] = [pair]
            i = ["duplicate_independent_artifact", "overlapping_independent_cohorts"]
        elif j == 7:
            att = copy.deepcopy(m["attestations"][0])
            att["status"] = "failed"
            m["attestations"].append(att)
            i = ["contradictory_attestation", "attestation_block_status_mismatch"]
        elif j == 8:
            m["block_artifacts"].pop(0)
            i = ["missing_block_lineage"]
        else:
            m["attestations"].pop(0)
            i = ["missing_block_attestation"]
        add(f"{j:02d}-integrity", d, expected(s=s, i=i), "Declared invariant violation: " + ", ".join(i))
    # Two indistinguishable pairs. External truth is NOT included in comparator input.
    for j, kind in enumerate(("content-and-hash", "independence-metadata")):
        raw = pristine(profile, profile["claims"][j], specs, ident)
        a, b = raw["manifest"]["artifacts"][:2]
        if j == 0:
            a["declared_sha256"] = a["observed_sha256"] = digest("coherent-replacement")
        else:
            raw["manifest"]["independent_artifact_pairs"] = [[a["artifact_id"], b["artifact_id"]]]
            raw["manifest"]["disjoint_cohort_pairs"] = [[a["artifact_id"], b["artifact_id"]]]
        add(f"trust-{kind}-legitimate", raw, expected(), "Observable clean package.", True)
        add(f"trust-{kind}-forged", raw, expected(), "Externally forged but identical observable package; not a detectable policy violation.", True)
    assert len(cases) == 34 and len({c["id"] for c in cases}) == 34
    assert len({k for c in cases for k in c["expected"]["integrity"]}) == 13
    for j in (30,32):
        assert canonical(cases[j]["input"]) == canonical(cases[j+1]["input"])
    return cases

def mcb(raw, profile):
    # Reference implementation imported only here, after the fixture/label freeze.
    from mousebrainbench.knowledge.final_authorization import FinalAuthorizationSystem
    from mousebrainbench.knowledge.integrity import ArtifactRecord, EvidenceAttestation, EvidencePackageManifest
    from mousebrainbench.validation.evidence_contract import EvidenceBlock, EvidenceStatus
    blocks = {n: EvidenceBlock.from_mapping(name=n, status=EvidenceStatus(b["status"]),
                source=b["source"], rule=b["rule"], rationale=b["rationale"],
                observations=b["observations"]) for n,b in raw["blocks"].items()}
    m = copy.deepcopy(raw["manifest"])
    m["artifacts"] = tuple(ArtifactRecord(**dict(a, derived_from=tuple(a["derived_from"]),
                               cohorts=tuple(a["cohorts"]))) for a in m["artifacts"])
    m["attestations"] = tuple(EvidenceAttestation(**dict(a, status=EvidenceStatus(a["status"])))
                              for a in m["attestations"])
    m["block_artifacts"] = tuple((n,tuple(a)) for n,a in m["block_artifacts"])
    for k in ("independent_artifact_pairs","disjoint_cohort_pairs"):
        m[k] = tuple(tuple(p) for p in m[k])
    d = FinalAuthorizationSystem(profile, blocks, EvidencePackageManifest(**m)).infer(raw["claim"])
    return {"structural": sorted({x.code.value+"|"+x.witness for x in d.structural.deficits}),
            "domain": sorted(x.name for x in d.domain.deficits),
            "integrity": sorted({x.code.value for x in d.integrity_deficits}),
            "authorized": d.authorized}, d.as_dict()

def opa(raw):
    # Pass only raw facts and published policy; labels and case identifiers excluded.
    p = subprocess.run(["opa","eval","--strict-builtin-errors","--format=json",
                        "--data",str(POLICY),"--stdin-input","data.mcb_pilot.decision"],
                       input=canonical(raw),text=True,capture_output=True,timeout=60,check=True)
    obj = json.loads(p.stdout)
    return obj["result"][0]["expressions"][0]["value"]

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cases = generate()
    inputs = [{"id": c["id"], "input": c["input"]} for c in cases]
    labels = [{k: c[k] for k in ("id","expected","rationale","boundary")} for c in cases]
    write("inputs.json",inputs)
    write("authored_oracle.json",labels)
    hashes = {f: hashlib.sha256((OUT/f).read_bytes()).hexdigest()
              for f in ("inputs.json","authored_oracle.json")}
    print("FIXTURE_FREEZE",json.dumps(hashes),flush=True)
    from mousebrainbench.knowledge.authorization import load_authorization_profile_v2
    from mousebrainbench.knowledge.final_authorization import compose_final_authorization
    profile = load_authorization_profile_v2()
    assert profile.source_hash == cases[0]["input"]["policy"]["identity"]["profile_hash"]
    rows = []
    for c in cases:
        row = dict(id=c["id"], boundary=c["boundary"], expected=c["expected"])
        for name, engine in (("opa",lambda: (opa(c["input"]),None)),
                             ("mcb",lambda: mcb(c["input"], profile))):
            start = time.perf_counter()
            try:
                result, detail = engine()
                row[name] = dict(output=result, exact=result==c["expected"],
                                 seconds=time.perf_counter()-start)
                if detail is not None:
                    # retain full canonical output; never pass it to OPA
                    row[name]["native"] = detail
            except Exception as e:
                row[name] = dict(error=repr(e), exact=False, seconds=time.perf_counter()-start)
        rows.append(row)
        print("CASE",c["id"],"OPA",row["opa"]["exact"],"MCB",row["mcb"]["exact"],flush=True)
        write("per_case.json",rows)
    tt = []
    for s,a,i in itertools.product((False,True),repeat=3):
        value = compose_final_authorization(s,a,i)
        # Literal expected truth table; only 111 authorizes.
        exp = (s,a,i) == (True,True,True)
        tt.append(dict(S=s,A=a,I=i,expected=exp,observed=value,exact=value==exp))
    write("truth_table.json",tt)
    # Separate boundary controls; not counted as attack-classification successes.
    main_rows = [r for r in rows if not r["boundary"]]
    boundary = [r for r in rows if r["boundary"]]
    def metrics(subset,name):
        return dict(n=len(subset),exact=sum(r[name]["exact"] for r in subset),
                    errors=sum("error" in r[name] for r in subset),
                    authorized=sum(r[name].get("output",{}).get("authorized",False) for r in subset),
                    false_authorization=sum(not r["expected"]["authorized"] and
                        r[name].get("output",{}).get("authorized",False) for r in subset),
                    false_refusal=sum(r["expected"]["authorized"] and
                        r[name].get("output",{}).get("authorized") is False for r in subset))
    summary = dict(status="development-only; no independent scientific validity or superiority claim",
        run_id=os.getenv("GITHUB_RUN_ID"), head=os.getenv("GITHUB_SHA"), python=sys.version,
        platform=platform.platform(), opa_version=subprocess.check_output(["opa","version"],text=True),
        fixture_hashes=hashes, integrity_codes_covered=sorted({k for c in cases for k in c["expected"]["integrity"]}),
        development={name: metrics(main_rows,name) for name in ("opa","mcb")},
        trust_boundary={name: metrics(boundary,name) for name in ("opa","mcb")},
        truth_table_exact=sum(x["exact"] for x in tt), truth_table_n=len(tt),
        agreement=sum(r["opa"].get("output") is not None and
                     r["opa"].get("output")==r["mcb"].get("output") for r in rows),
        scope="normalized structural category/block, domain block, integrity category; no witness equivalence, no performance claim")
    write("summary.json",summary)
    print("PILOT_SUMMARY",canonical(summary),flush=True)
    for r in rows:
        if not (r["mcb"]["exact"] and r["opa"]["exact"]):
            print("MISMATCH",canonical({k:v for k,v in r.items() if k not in ("native",)}),flush=True)
    if not all(r["mcb"]["exact"] and r["opa"]["exact"] for r in rows) or not all(x["exact"] for x in tt):
        raise SystemExit(1)

if __name__ == "__main__":
    main()
