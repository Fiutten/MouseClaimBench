package mcb_pilot

import rego.v1

m := input.manifest
blocks := input.blocks
required := input.policy.required
spec := input.policy.observations
ids := {a.artifact_id | some a in m.artifacts}
names := object.keys(blocks)
allowed := {"passed", "failed", "unknown", "not_applicable", "requires_review"}

present(v) if { is_string(v); trim_space(v) != "" }
present(v) if { is_array(v); count(v) > 0 }
present(v) if { is_object(v); count(v) > 0 }
present(v) if { is_number(v) }
present(v) if { is_boolean(v) }

bad_meta(n) if {
    some field in ["source", "rule", "rationale"]
    not present(object.get(blocks[n], field, null))
}
bad_obs(n) if {
    some field in spec[n]
    not present(object.get(blocks[n].observations, field, null))
}
wrong_identity if {
    some k in ["profile_id", "profile_version", "profile_hash"]
    m[k] != input.policy.identity[k]
}

structural contains "missing_or_invalid_package_field|package" if { wrong_identity }
structural contains sprintf("missing_required_block|%s", [n]) if {
    some n in required
    not n in names
}
structural contains sprintf("invalid_or_missing_status|%s", [n]) if {
    some n in required
    n in names
    not blocks[n].status in allowed
}
structural contains sprintf("missing_fact_metadata|%s", [n]) if {
    some n in required
    n in names
    bad_meta(n)
}
structural contains sprintf("missing_required_observation|%s", [n]) if {
    some n in required
    blocks[n].status == "passed"
    bad_obs(n)
}

domain contains n if { some n in required; not n in names }
domain contains n if { some n in required; n in names; blocks[n].status != "passed" }
domain contains n if { some n in required; blocks[n].status == "passed"; bad_meta(n) }
domain contains n if { some n in required; blocks[n].status == "passed"; bad_obs(n) }

integrity contains "profile_identity_mismatch" if { wrong_identity }
integrity contains "duplicate_artifact_id" if {
    count(ids) != count(m.artifacts)
}
lineage_names := {l[0] | some l in m.block_artifacts}
integrity contains "duplicate_block_lineage" if {
    count(lineage_names) != count(m.block_artifacts)
}
integrity contains "artifact_hash_mismatch" if {
    some a in m.artifacts
    not regex.match("^sha256:[0-9a-f]{64}$", a.declared_sha256)
}
integrity contains "artifact_hash_mismatch" if {
    some a in m.artifacts
    a.observed_sha256 != a.declared_sha256
}
refs contains r if { some a in m.artifacts; some r in a.derived_from }
refs contains r if { some l in m.block_artifacts; some r in l[1] }
refs contains r if { some a in m.attestations; r := a.artifact_id }
refs contains r if { some p in m.independent_artifact_pairs; some r in p }
refs contains r if { some p in m.disjoint_cohort_pairs; some r in p }
integrity contains "unknown_provenance_reference" if { count(refs - ids) > 0 }
attested := {a.block_name | some a in m.attestations}
integrity contains "unknown_block_reference" if {
    count((lineage_names | attested) - names) > 0
}
parents := {id: {p | some a in m.artifacts; a.artifact_id == id; some p in a.derived_from} | some id in ids}
integrity contains "provenance_cycle" if {
    some a in m.artifacts
    some p in a.derived_from
    a.artifact_id in graph.reachable(parents, {p})
}
integrity contains "duplicate_independent_artifact" if {
    some p in m.independent_artifact_pairs
    p[0] == p[1]
}
integrity contains "duplicate_independent_artifact" if {
    some p in m.independent_artifact_pairs
    some a in m.artifacts
    some b in m.artifacts
    a.artifact_id == p[0]
    b.artifact_id == p[1]
    a.declared_sha256 == b.declared_sha256
}
integrity contains "duplicate_independent_artifact" if {
    some p in m.independent_artifact_pairs
    some a in m.artifacts
    some b in m.artifacts
    a.artifact_id == p[0]
    b.artifact_id == p[1]
    a.study_id != ""
    a.data_generation_id != ""
    a.study_id == b.study_id
    a.data_generation_id == b.data_generation_id
}
integrity contains "overlapping_independent_cohorts" if {
    some p in m.disjoint_cohort_pairs
    p[0] == p[1]
}
integrity contains "overlapping_independent_cohorts" if {
    some p in m.disjoint_cohort_pairs
    some a in m.artifacts
    some b in m.artifacts
    a.artifact_id == p[0]
    b.artifact_id == p[1]
    some c in a.cohorts
    c in b.cohorts
}
integrity contains "contradictory_attestation" if {
    some a in m.attestations
    some b in m.attestations
    a.block_name == b.block_name
    a.status != b.status
}
integrity contains "attestation_block_status_mismatch" if {
    some a in m.attestations
    a.block_name in names
    a.status != blocks[a.block_name].status
}
has_lineage(n) if {
    some l in m.block_artifacts
    l[0] == n
    count(l[1]) > 0
}
integrity contains "missing_block_lineage" if {
    some n in names
    not has_lineage(n)
}
integrity contains "missing_block_attestation" if { count(names - attested) > 0 }

default authorized := false
authorized if { count(structural) == 0; count(domain) == 0; count(integrity) == 0 }
decision := {"structural": sort(structural), "domain": sort(domain), "integrity": sort(integrity), "authorized": authorized}
