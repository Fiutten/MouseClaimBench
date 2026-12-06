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
- **Prepared manuscript:** [single-source KAIS LaTeX](https://github.com/Fiutten/MouseClaimBench/blob/work/kais-single-source-20261120/paper/kais/MouseClaimBench_KAIS_single.tex) on branch `work/kais-single-source-20261120`; bibliography, five figures, formatting and build QA documented in [KAIS README](https://github.com/Fiutten/MouseClaimBench/blob/work/kais-single-source-20261120/paper/kais/README.md).
- **Version identification (prepared source):** SHA-256 `a3c70243f13b401f717ea41c5e5fb452d9ba10cf40cb9f3a8e6e9e6dcbaa2056`. The exact files uploaded in the submission portal have **not** been independently compared with this source: do not assert a byte-for-byte match.
- **Journal manuscript number:** not yet provided.
- **Editorial acknowledgement / handling editor / reviewer assignment:** not provided; status beyond author-reported submission is unknown.
- **Companion relationship:** MouseBrainBench is identified separately in the submitted manuscript; see [traceability report](https://github.com/Fiutten/MouseClaimBench/blob/work/kais-single-source-20261120/docs/KAIS_MANUSCRIPT_TRACEABILITY_20261120.md).
- **Scientific evidence and frozen results:** unchanged by this editorial status update.
- **Historical branch:** `main` continues to carry the prior research release and historical manuscript. The KAIS-specific manuscript lives on `work/kais-single-source-20261120`.

## Next editorial updates

Record the KAIS manuscript identifier and journal acknowledgement when available. Append dated entries for editor assignment, revision requests, decisions, and resubmissions; do not rewrite historical events or infer progress from elapsed time.

## Handling-editor feedback — 6 December 2026

The corresponding author reported feedback from KAIS: the topic is interesting and relevant, but the comparative studies and recent references/baselines from TKDE, TKDD, KAIS, KDD and ICDM are insufficient. The supplied excerpt does not specify the formal decision, manuscript identifier or deadline. Status: **editorial feedback received; comparative audit initiated**.

The [comparative audit and baseline selection](https://github.com/Fiutten/MouseClaimBench/tree/work/kais-comparative-audit-20261206/docs/kais_comparative_audit_20261206) record the targeted 2023–2026 screening (38 distinct records), code provenance and methodological risks, selection decisions, and bounded feasibility protocol. Phase 1/2 documentation is committed; no new experiments have been performed. Full evaluation and resubmission are not authorized. The submitted-preparation source and historical results remain unchanged.

## Comparative feasibility pilot — 6 December 2026

The corresponding author authorized GitHub Actions instead of Codex. Four experimental workflows completed successfully on `work/kais-comparative-audit-20261206`: OPA/Rego, independently authored SHACL-SPARQL, Shifty using the same SHACL policy, and upstream GLADPro (KDD 2025) one-epoch compatibility smoke. All four policy configurations (including canonical MouseClaimBench) agreed on 30 authored development packages and four trust-boundary controls; no accuracy advantage was observed. GLADPro ran on its upstream BA-TYPE dataset only, not on MouseClaimBench. See the [observed Phase 3A report](https://github.com/Fiutten/MouseClaimBench/blob/work/kais-comparative-audit-20261206/docs/kais_comparative_audit_20261206/phase3a_observed_report.md). This is feasibility, not independent evaluation, publication-level comparison or a new editorial decision. No manuscript edit, mass experiment, or resubmission. Full evaluation requires an independently reviewed frozen corpus and witness/representation audit; GADTrans remains HOLD pending licensing and protocol correction.

## Final comparative evaluation — 6 December 2026

The author requested completion of the comparative work in one intervention. Seven experimental workflows (nine jobs) succeeded on the dedicated KAIS audit branch. [Final comparative report and publication decision](https://github.com/Fiutten/MouseClaimBench/blob/work/kais-comparative-audit-20261206/docs/kais_comparative_audit_20261206/FINAL_COMPARATIVE_REPORT.md) records the exact policy tie on 140 held-out synthetic packages, witness and restricted counterfactual ties, practical efficiency benchmark, actual GLADPro graph comparison and fresh-cohort sensitivity, and GADTrans license blocker. Nine original result ZIPs and verified SHA-256 digests are permanently archived at commit 02bb2f2104c30b251d8926ebff284fb511864d74. A failed archival aggregation was corrected without rerunning scientific jobs. **NO-GO for resubmission as a superior authorization architecture**; no independent expert validation. No manuscript edit, new submission or inferred editorial decision. Historical code and results unchanged.

## JWS final preflight — 6 December 2026

Journal of Web Semantics selected for the benchmark/resource framing. Revised manuscript title: *MouseClaimBench: A Cross-Engine Benchmark for Integrity-Aware Scientific Claim Authorization*. Exact source package synchronized and verified on [work/jws-benchmark-20261206](https://github.com/Fiutten/MouseClaimBench/tree/work/jws-benchmark-20261206/paper/jws); source synchronization commit 5f37aa057c9da60b54167757b65489caf729864e, final preparation commit 6ac3aeb92a63425bd177e6896c674fd08984eeb8. Fresh compile succeeded, no scientific result changed. URJC Elsevier agreement covers hybrid journals only, while JWS is listed as gold OA; funding not confirmed. Formal KAIS closure, coauthor review/rights approval, explicit resource licensing and journal-specific guide/type/length remain gates. No payment, new submission or approvals inferred. See [final preparation README](https://github.com/Fiutten/MouseClaimBench/blob/work/jws-benchmark-20261206/paper/jws/README.md).

## 7 December 2026 — KAIS route closed internally; JWS author review

The corresponding author instructed closure of the KAIS route (no further KAIS revision or resubmission), removal of funding from the internal blockers, and JWS bibliometric and length checks before coauthor review. **Internal KAIS route CLOSED; publisher terminal status unverified.** Only a feedback excerpt is available; connected browser access failed, and no withdrawal or editorial email was sent. If still active, author must withdraw and confirm closure before another submission. JWS JCR 2025 (released 17 June 2026): JIF 3.2, SCIE, Software Engineering Q2 (50/128), Information Systems Q2 (130/266), AI Q3 (111/210), corroborated secondary ranks, publisher JIF. Historical guidance recommends 15–25 double-column pages with justified exceptions; current guide inaccessible. Diagnostic double-column compile 31 pages (not submission-ready); existing 51-page single-column PDF unchanged, abstract 169 words, 6 keywords, 5 highlights compliant with known guidance. GO for coauthor review, not external submission. See [JWS audit](https://github.com/Fiutten/MouseClaimBench/blob/work/jws-benchmark-20261206/docs/JWS_EDITORIAL_REQUIREMENTS_20261207.md). No new experiments or manuscript edits.
