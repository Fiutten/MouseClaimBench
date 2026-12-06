# MouseClaimBench — editorial submission history

This log records author-reported editorial actions. It is separate from the reproducibility and scientific-validation reports; journal acknowledgements and editorial decisions are not independently inferred.

| Date (Europe/Madrid) | Journal | Status | Manuscript title | Source |
| --- | --- | --- | --- | --- |
| 2026-11-20 | *Knowledge and Information Systems* (Springer Nature) | **Submitted** (reported by corresponding author on 2026-11-20) | *MouseClaimBench: Non-Compensatory Knowledge-Based Authorization of Scientific Claims with Evidence Integrity* | Author notification in project conversation |
| Before 2026-11-20 | *Data & Knowledge Engineering* (Elsevier) | Rejected at editorial screening: journal scope (not peer review) | *MouseClaimBench: A Knowledge-Based Architecture for Integrity-Aware Scientific Claim Authorization* | Editorial letter; manuscript DATAK-D-26-02368 |

## KAIS submission — recorded facts and pending identifiers

- **Status:** submitted, as reported by the corresponding author on 20 November 2026. This entry is a record of the author's confirmation, **not** verification against the journal's submission system.
- **Submission date:** 2026-11-20 (date of author notification; precise portal submission timestamp has not been independently checked).
- **Journal:** *Knowledge and Information Systems* (KAIS), Springer Nature.
- **Manuscript title:** *MouseClaimBench: Non-Compensatory Knowledge-Based Authorization of Scientific Claims with Evidence Integrity*.
- **Prepared manuscript:** [single-source KAIS LaTeX](../paper/kais/MouseClaimBench_KAIS_single.tex) on branch `work/kais-single-source-20261120`; bibliography, five figures, formatting and build QA documented in [KAIS README](../paper/kais/README.md).
- **Version identification (prepared source):** SHA-256 `a3c70243f13b401f717ea41c5e5fb452d9ba10cf40cb9f3a8e6e9e6dcbaa2056`. The exact files uploaded in the submission portal have **not** been independently compared with this source: do not assert a byte-for-byte match.
- **Journal manuscript number:** not yet provided.
- **Editorial acknowledgement / handling editor / reviewer assignment:** not provided; status beyond author-reported submission is unknown.
- **Companion relationship:** MouseBrainBench is identified separately in the submitted manuscript; see [traceability report](../docs/KAIS_MANUSCRIPT_TRACEABILITY_20261120.md).
- **Scientific evidence and frozen results:** unchanged by this editorial status update.
- **Historical branch:** `main` continues to carry the prior research release and historical manuscript. The KAIS-specific manuscript lives on `work/kais-single-source-20261120`.

## Next editorial updates

Record the KAIS manuscript identifier and journal acknowledgement when available. Append dated entries for editor assignment, revision requests, decisions, and resubmissions; do not rewrite historical events or infer progress from elapsed time.

## Handling-editor feedback — 6 December 2026

The corresponding author reported feedback from KAIS: the topic is interesting and relevant, but the comparative studies and recent references/baselines from TKDE, TKDD, KAIS, KDD and ICDM are insufficient. The supplied excerpt does not specify the formal decision, manuscript identifier or deadline. Status: **editorial feedback received; comparative audit initiated**.

The [comparative audit and baseline selection](https://github.com/Fiutten/MouseClaimBench/tree/work/kais-comparative-audit-20261206/docs/kais_comparative_audit_20261206) record the targeted 2023–2026 screening (38 distinct records), code provenance and methodological risks, selection decisions, and bounded feasibility protocol. Phase 1/2 documentation is committed; no new experiments have been performed. Full evaluation and resubmission are not authorized. The submitted-preparation source and historical results remain unchanged.

## Comparative feasibility pilot — 6 December 2026

Four GitHub Actions experiments and the archive workflow succeeded. [Observed Phase 3A report](kais_comparative_audit_20261206/phase3a_observed_report.md). All four policy configurations tie on 30 development cases and four paired trust controls; GLADPro compatibility smoke ran on upstream BA-TYPE only. Original artifacts permanently archived (commit e12952cb25f503066a6563989c56f238ed075ff1). No manuscript alteration, full experiment, resubmission or new editorial decision. B3/B6 HOLD; independent corpus and explanation-witness mapping needed.

## Final comparative evaluation — 6 December 2026

[Final report](kais_comparative_audit_20261206/FINAL_COMPARATIVE_REPORT.md): completed seven experimental GitHub Actions runs (nine jobs), including actual GLADPro graph benchmark and new-cohort sensitivity, with nine original artifacts permanently verified in Git. Symbolic engines tie on 140 synthetic test packages, targeted integrity witnesses and restricted counterfactuals; OPA/Shifty faster in evaluated implementation settings. GADTrans not executed (no license identified). **No-go for resubmission as a superior authorization architecture**, no independent expert validation. No manuscript change, submission, or inferred editorial decision. Archive run 47687311384, commit 02bb2f2104c30b251d8926ebff284fb511864d74.

## JWS selection and benchmark-oriented manuscript revision — 6 December 2026

Journal of Web Semantics selected as candidate for a benchmark-oriented revision. Title: MouseClaimBench: A Cross-Engine Benchmark for Integrity-Aware Scientific Claim Authorization. The local Elsevier source package was revised and compiled, with all comparative results and limitations retained. See [revision and exact artifact identities](JWS_REVISION_20261206.md). The revised package has not been uploaded to GitHub; local network access prevents direct transfer. No new submission, license assignment, formal KAIS decision, or independent validation is asserted. Historical sources and results unchanged.

### JWS final preflight — 6 December 2026

Exact revised sources are now synchronized at paper/jws on the JWS branch, with a SHA-256/Git blob manifest. AI disclosure updated; no scientific changes. Standard URJC Elsevier agreement covers hybrid titles only; JWS OA funding unconfirmed. Journal-specific guide, rights-holder licensing approval, coauthor review and formal KAIS closure remain required. No submission or payment made.

## 7 December 2026 — KAIS route closed internally; JWS author review

The corresponding author instructed closure of the KAIS route (no further KAIS revision or resubmission), removal of funding from the internal blockers, and JWS bibliometric and length checks before coauthor review. **Internal KAIS route CLOSED; publisher terminal status unverified.** Only a feedback excerpt is available; connected browser access failed, and no withdrawal or editorial email was sent. If still active, author must withdraw and confirm closure before another submission. JWS JCR 2025 (released 17 June 2026): JIF 3.2, SCIE, Software Engineering Q2 (50/128), Information Systems Q2 (130/266), AI Q3 (111/210), corroborated secondary ranks, publisher JIF. Historical guidance recommends 15–25 double-column pages with justified exceptions; current guide inaccessible. Diagnostic double-column compile 31 pages (not submission-ready); existing 51-page single-column PDF unchanged, abstract 169 words, 6 keywords, 5 highlights compliant with known guidance. GO for coauthor review, not external submission. See [JWS audit](https://github.com/Fiutten/MouseClaimBench/blob/work/jws-benchmark-20261206/docs/JWS_EDITORIAL_REQUIREMENTS_20261207.md). No new experiments or manuscript edits.
