package mcb_pilot
import rego.v1

# Witness strings are input-level identifiers, not outputs of MCB.
# Category-level relation reuses the independent policy's raw input bindings.
witnesses contains ["profile_identity_mismatch", m[k]] if {
    some k in ["profile_id","profile_version","profile_hash"]
    m[k] != input.policy.identity[k]
}
witnesses contains ["duplicate_artifact_id", a.artifact_id] if {
    some j,k
    a := m.artifacts[j]
    b := m.artifacts[k]
    j != k
    a.artifact_id == b.artifact_id
}
witnesses contains ["duplicate_block_lineage", a[0]] if {
    some j,k
    a := m.block_artifacts[j]
    b := m.block_artifacts[k]
    j != k
    a[0] == b[0]
}
witnesses contains ["artifact_hash_mismatch", a.artifact_id] if {
    some a in m.artifacts
    not regex.match("^sha256:[0-9a-f]{64}$", a.declared_sha256)
}
witnesses contains ["artifact_hash_mismatch", a.artifact_id] if {
    some a in m.artifacts
    a.observed_sha256 != a.declared_sha256
}
witnesses contains ["unknown_provenance_reference", r] if { some r in refs - ids }
witnesses contains ["unknown_block_reference", n] if { some n in (lineage_names | attested) - names }
witnesses contains ["provenance_cycle", a.artifact_id] if {
    some a in m.artifacts
    some p in a.derived_from
    a.artifact_id in graph.reachable(parents,{p})
}
bad_independent(p) if { p[0]==p[1] }
bad_independent(p) if {
    some a in m.artifacts
    some b in m.artifacts
    a.artifact_id==p[0]
    b.artifact_id==p[1]
    a.declared_sha256==b.declared_sha256
}
bad_independent(p) if {
    some a in m.artifacts
    some b in m.artifacts
    a.artifact_id==p[0]
    b.artifact_id==p[1]
    a.study_id!=""
    a.data_generation_id!=""
    a.study_id==b.study_id
    a.data_generation_id==b.data_generation_id
}
witnesses contains ["duplicate_independent_artifact", x] if {
    some p in m.independent_artifact_pairs
    bad_independent(p)
    some x in p
}
bad_cohort(p) if { p[0]==p[1] }
bad_cohort(p) if {
    some a in m.artifacts
    some b in m.artifacts
    a.artifact_id==p[0]
    b.artifact_id==p[1]
    some c in a.cohorts
    c in b.cohorts
}
witnesses contains ["overlapping_independent_cohorts", x] if {
    some p in m.disjoint_cohort_pairs
    bad_cohort(p)
    some x in p
}
witnesses contains ["contradictory_attestation", a.block_name] if {
    some a in m.attestations
    some b in m.attestations
    a.block_name==b.block_name
    a.status!=b.status
}
witnesses contains ["attestation_block_status_mismatch", a.block_name] if {
    some a in m.attestations
    a.block_name in names
    a.status!=blocks[a.block_name].status
}
witnesses contains ["missing_block_lineage", n] if {
    some n in names
    not has_lineage(n)
}
witnesses contains ["missing_block_attestation", n] if { some n in names-attested }
with_witnesses := {"decision": decision, "witnesses": sort(witnesses)}
