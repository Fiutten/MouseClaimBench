# Editorial action log — 2026-12-06

Author reported handling-editor feedback from KAIS. Topic interesting/relevant; insufficient comparative studies and recent references/baselines from TKDE, TKDD, KAIS, KDD and ICDM. No manuscript number, complete decision letter, formal decision type or editorial deadline supplied. Status: feedback received; comparative evaluation work initiated. Do not describe this as an invitation, rejection, or revision decision.

Actions:
- Read submitted-preparation branch and prior audit/QA, identified missing external baselines.
- Created work/kais-comparative-audit-20261206 from 1417401be1f72734101d06eb85e150d344c8ae04.
- Searched targeted 2023–2026 sources; recorded screening and query log.
- Checked source code, licenses and pinned commits for three candidates; detected test-selection risks; documented scope and conditional blockers.
- Selected strong policy comparators and publication-derived anomaly detectors; drafted controlled pilot protocol and Codex instructions.
- No changes to manuscript, prior results, software, bibliography, experiment scripts or submitted branch. No tests or new experiments run. No new journal submission.
- Next: human approval for Phase 3A feasibility; exact manuscript ID/decision and deadline when available.

## 6 December 2026 — user-authorized Phase 3A execution

Replaced Codex with GitHub Actions. Implementation and evidence commits: 2ea7163 (OPA), 453c225 (OPA results), e764d9a (SHACL), 71d1316 (SHACL results and GLADPro smoke), 8bb1b40 (GLADPro results and Shifty), 09194ab (Shifty and observed report plus archive job), e12952c (verified raw archives). All five runs completed successfully. Main editorial history updated at 1d912b10. Four configurations tied; no demonstrated accuracy advantage. GLADPro tested only on BA-TYPE. No claim of independent held-out evidence; do not resubmit. See phase3a_observed_report.md for links and decisions.

## 6 December 2026 — complete comparative evaluation

Author asked to complete work without incremental approval requests. Seven experimental workflows (nine jobs) completed: 47685886761, 47686020236 (redundant policy trigger documented/fixed), 47686020297, 47686205043, 47686461976 (three seeds), 47686585644, 47686832158. First archive/aggregation run 47687198135 failed on seed join; fixed at 72c8463, corrected run 47687311384 succeeded with nine verified ZIPs and bootstrap, commit 02bb2f2. No experiments repeated for archive fix. [Final report](FINAL_COMPARATIVE_REPORT.md): exact symbolic tie, no measured explanation or overall efficiency advantage, weak bounded anomaly detection with GLADPro, B6 blocked. NO-GO for current architecture-oriented resubmission. Historical code, results and manuscript unchanged. No new editorial decision.
