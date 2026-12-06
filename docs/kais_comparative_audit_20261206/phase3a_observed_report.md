# Phase 3A observed comparative pilot — 2026-12-06

User authorized GitHub Actions (not Codex). Four real experimental workflows completed; archive workflow records the original result ZIPs separately after digest verification.

| Configuration | Normalized exact on 30 development packages | Incorrect authorizations | Incorrect refusals | Execution errors | Trust controls authorized |
|---|---:|---:|---:|---:|---:|
| MCB canonical three-gate | 30/30 | 0 | 0 | 0 | 4/4 |
| OPA/Rego B2 | 30/30 | 0 | 0 | 0 | 4/4 |
| independent SHACL-SPARQL B1 / pySHACL | 30/30 | 0 | 0 | 0 | 4/4 |
| Shifty B4, 0.7.0a3 same B1 policy | 30/30 | 0 | 0 | 0 | 4/4 |

All three policy comparators match the authored oracle and MCB at normalized category/block-level. The structural report is compared by category/block, domain by unmet block, integrity by category. Not exact artifact witnesses, statuses, explanation fidelity, speed, maintenance effort or independent scientific validity. Shared input/label hashes verified by subsequent jobs; 13 integrity categories represented, not all branches exhaustively exercised. Four paired trust controls authorized by all engines, not detected attacks. Canonical truth table 8/8; only MCB composition unit tests. No new biological evidence or altered historical corpus. **No measured accuracy advantage** for MCB. Full experiment remains NO-GO until separate held-out corpus and protocol reviewed. Need investigate differentiation in trace/witness quality, portability and resource costs, not manufacture weak baselines.

## Source and execution

- B2: [run 47675130659](https://github.com/Fiutten/MouseClaimBench/actions/runs/47675130659), source 2ea716343d455372dfdb675ee672366d550d215b; OPA 1.4.2, validated Rego, checksum verified. [Observed report](phase3a_opa_observed.md).
- B1: [run 47675485687](https://github.com/Fiutten/MouseClaimBench/actions/runs/47675485687), source e764d9a811d177f480f968bc012d5940b32b54e3; independent RDF and 25 constraints; pySHACL engine shared with MCB's structural gate. [Observed report](phase3a_shacl_observed.md).
- B5: [run 47675723359](https://github.com/Fiutten/MouseClaimBench/actions/runs/47675723359), source 71d1316afce43e9b34bc3261e2c225d391dd3606; GLADPro KDD 2025 pinned upstream, CPU original-compatible versions, 720 normal training/200 test (20 anomalies), single fixed epoch. All five metrics finite, graph AUC 0.5116667 only a smoke metric; no MCB classification or headline replication. [Observed report](phase3a_gladpro_observed.md).
- B4: [run 47675915997](https://github.com/Fiutten/MouseClaimBench/actions/runs/47675915997), source 8bb1b4018a13d09260bc58ccc48504f43332132d. Shifty release v0.7.0-alpha.3 (2026-12-04), wheel checksum verified, source tag 84bd22183c33481a1d36fcf2ab68390986a5be7c. Upstream minCount example passed; matched 25 B1 SPARQL constraints, strict unsupported errors, all 34 exact. Associated paper is a preprint; report outputs not proof traces. Upstream feature documentation states arbitrary SPARQL constraints opaque to evidence and blocked for repair, so no explanation/repair comparison yet.

## Decisions after observations

B1/B2/B4: GO for further controlled evaluation; tie. B5: GO for adapter and corpus design, no comparative metrics until group-held-out graph benchmark and validation-only selection. B3: HOLD; cannot calibrate or compare score-veto on tiny authored development set without misleading claims; must specify primitive features and validation policy before evaluation. B6: HOLD due license and upstream evaluation risks; no execution. All remaining candidate references retained in phase 1 screening. No mass experiments, no manuscript or bibliography edits, no resubmission; editor's request for published comparative baselines is not yet resolved. Next: manual review of independent specification labels, occurrence encoding, all 13 edge cases, artifact witness mapping, and independent corpus plan. Reassess novelty if strong methods tie on all meaningful endpoints. Do not move into new neuroscience data or companion MouseBrainBench.

Artifacts: [manifest](../../results/kais_comparative_pilot/artifact_manifest.json); raw archive workflow verifies each original ZIP's SHA-256 and length before a branch-scoped commit. This report does not assert archive success until separately verified.

## Permanent artifact preservation (verified)

[Archive run 47676089574](https://github.com/Fiutten/MouseClaimBench/actions/runs/47676089574) completed successfully. GitHub Actions downloaded the four exact original artifacts, verified SHA-256, byte length, ZIP CRC and safe filenames, and committed only four ZIP files at [e12952c](https://github.com/Fiutten/MouseClaimBench/commit/e12952cb25f503066a6563989c56f238ed075ff1). Verified branch tree includes all four archives at `results/kais_comparative_pilot/raw_archives/`. They are durable Git-tracked copies independent of Actions artifact expiration. The archive job alone had branch-scoped intended contents-write behavior; experimental jobs used read-only permissions. All four experimental runs and archive run succeeded. Canonical manuscript blob remains 0023b7367b8c00d7533c4dfb0161dbdaf9d5df24. No historical results changed. Node.js action runtime deprecation warnings observed; not experimental failures. Main history update commit 1d912b10c1f72ad09cea85a116cd0c118c99478f.
