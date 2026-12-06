# MouseClaimBench — final comparative evaluation and publication decision

**Date:** 2026-12-06. Author instruction: complete the comparative experiments in one intervention using GitHub Actions, without Codex. All seven experimental workflow runs (nine jobs, including three parallel sensitivity seeds and an unintended duplicate policy run) completed successfully. A first archival/statistical aggregation run failed solely due to a missing per-row seed field; it was corrected without rerunning experimental code. The corrected archive run succeeded and preserved all nine original result ZIPs and verified SHA-256 values. This is the final observed comparison for the declared scope, not a claim that external expert validation has been completed.

## Executive verdict

**NO-GO for resubmission as a superior authorization architecture.** Under the same author-defined policy, general-purpose OPA/Rego and independently authored SHACL-SPARQL on pySHACL and Shifty match canonical MCB in normalized decisions, deficit categories/blocks, targeted integrity witnesses, and restricted counterfactual status restorations. OPA and Shifty have lower measured practical latency. MCB scales substantially better than this particular unoptimized full-policy pySHACL translation at the largest tested size. GLADPro (KDD 2025) was actually evaluated on evidence-package graphs, but unsupervised anomaly detection differs from executing a given policy; its low discrimination does not establish general superiority of MCB. The viable reframing is a versioned domain-specific specification and reproducible implementation-agnostic benchmark, not a uniquely capable reasoning engine. No further bulk tests of the same kind or manuscript resubmission are recommended. The missing expert review of the profile and independent scientific/domain validation remain genuine limits.

## Corpus and oracle

- Primary frozen corpus: 700 typed synthetic packages, 100 parent groups, 10 claims, seven variants per parent. 420 train, 140 validation, 140 test; 60/20/20 disjoint groups. Test has 40 valid and 100 defective packages. Test labels are specification-derived authored mutation expectations, not outputs of any comparator, not external expert labels. Same input SHA-256 `e7d6db2e042d2865703133e314817e1f2fb163358376a61d2b1bba8725e5adc9` and oracle SHA-256 `5c781987ce7345cea619d7ceb6b9a5d9eceb99afdf763cbc4f50337ab1d005fb` verified across primary policy, repeat, graph and witness runs. All 13 integrity categories represented. Parent separation does not eliminate shared mutation-template dependence. No leave-one-claim-out or human validation claim.
- Sensitivity cohort: original train/validation retained, 140 new test packages from 20 fresh parent groups. All 13 categories represented, no exclusion due to the predeclared five-iteration colored WL signature check, including comparison against the previously tested cohort. No graph-isomorphism or exhaustive leakage proof. Sensitivity input/oracle hashes `114451a39b1dc1f3ea5834d6a34bed8f07ac7aadf1d2fd3ce6373873bffc5f4f` / `23d0d3fbf61cf8798c728f0053a2cb626411b2bb98fbabc85a0cd0863bc65793`. Primary and sensitivity test sets are distinct; the 140 sensitivity cases were evaluated with GLADPro, not separately with all symbolic engines. Do not double-count the repeated policy workflow.
- Raw labels, graph predictions, decisions, native reports, environment inventories, graph selection data/checkpoints and timing samples are preserved in [original archives](../../results/kais_comparative_final/raw_archives/), with [digest manifest](../../results/kais_comparative_final/artifact_manifest.json) and [extracted summaries](../../results/kais_comparative_final/observed/).

## 1. Policy conformance and compensation

| Configuration | Decision exact | Normalized deficits exact | Micro F1 | False authorizations / 100 | False refusals / 40 | Errors |
|---|---:|---:|---:|---:|---:|---:|
| Canonical MCB | 140/140 | 140/140 | 1.000 | 0 | 0 | 0 |
| OPA 1.4.2 / Rego | 140/140 | 140/140 | 1.000 | 0 | 0 | 0 |
| Independent SHACL-SPARQL / pySHACL | 140/140 | 140/140 | 1.000 | 0 | 0 | 0 |
| Shifty 0.7.0a3, same independent SHACL policy | 140/140 | 140/140 | 1.000 | 0 | 0 | 0 |

B1 and B2 are independently authored policy translations of the same declared specification, not independently established scientific criteria. B4 shares the B1 policy and RDF representation but uses another engine. B1 uses the same pySHACL backend as the canonical MCB structural gate. Exact ties demonstrate portability of the encoded policy, not external scientific validity or universal equivalence.

B3: equal-weight satisfaction score derived from the independent OPA check outputs (not a learned independent classifier). Validation-only threshold maximizing balanced accuracy (ties favor larger threshold) = 1.0; calibrated threshold and veto version both have zero errors on 140 test packages. The illustrative fixed 0.9 cutoff incorrectly authorizes 90/100 defective packages. Do not portray the arbitrarily fixed 0.9 cutoff as a strong baseline. The validation-calibrated result supports noncompensation but also demonstrates that other methods can implement it.

Runs: [47685886761](https://github.com/Fiutten/MouseClaimBench/actions/runs/47685886761), source `319fe9e54091d6dcbf70bd0926817bffac7f3fa8`; [47686020236](https://github.com/Fiutten/MouseClaimBench/actions/runs/47686020236), source `69ec1216c3cd6e7dc5c11d239b0e44483e06cd6c`, redundant trigger from broad path filter when graph code was added. Both have identical decision/deficit outcomes and hashes; latency varies. The workflow path was narrowed in `c862514b6c9503034c9508b7b582a4c7ce8e7874`. No new independent test cases in repeat.

## 2. Integrity witnesses and restricted counterfactuals

All four engines return the correct categories for 60 affected packages and recover 71/71 authored (category, affected-entity) target pairs. This required strengthening Rego and SHACL to project witnesses from independent raw bindings, rather than handicapping competitors with category-only outputs. Target recall is not precision or completeness of all legitimate witnesses, proof tree quality, repair minimality in arbitrary graphs, or human utility. No comparison of natural-language explanations or GLADPro subgraph localization.

All four engines recover exact deficit sets for 10 controlled counterfactual packages (one per claim), 10/10 sufficient status-and-attestation restorations, 27/27 leave-one-required-restoration-out necessity checks. Restorations are restricted to deliberately degraded blocks and matching attestations. No claim of global minimal repairs or scientific counterfactual evidence generation.

Runs: [47686205043](https://github.com/Fiutten/MouseClaimBench/actions/runs/47686205043), source `c862514b6c9503034c9508b7b582a4c7ce8e7874`; [47686832158](https://github.com/Fiutten/MouseClaimBench/actions/runs/47686832158), source `403ae964effb6681cc9f483fe40a232960d70e6e`. Historical 51,480 explanation checks remain untouched and were not repeated.

## 3. Practical efficiency

Each engine in a separate worker on a single runner, OPA persistent local HTTP service, first call separated from setup and timed calls, 12 base packages (three claim sizes, two parent groups per claim, clean/mixed), three sizes, two randomized passes, 72 calls/engine, 24 per size. Every engine 72/72 exact. Artifact chain added without changing expected decision. Summed process-tree RSS sampled at 20 ms, can count shared pages more than once. Normalized decision endpoint is identical but native details and implementation/compilation work differ; timings are not optimized theoretical engine complexity or cross-hardware results.

| Engine | 3–24 artifacts, median ms | 28–49, ms | 103–124, ms | Peak sampled RSS MiB |
|---|---:|---:|---:|---:|
| MCB | 332.33 | 315.35 | 343.80 | 85.8 |
| OPA persistent | 2.85 | 4.99 | 24.77 | 74.0 |
| pySHACL independent | 280.07 | 553.81 | 8931.45 | 55.4 |
| Shifty | 10.92 | 15.42 | 40.40 | 78.9 |

Source `9568bd568a6dc9b8d022be3d06d940a5f0683a0e`, [run 47686585644](https://github.com/Fiutten/MouseClaimBench/actions/runs/47686585644). Primary policy run also retained single-pass measurements, which used OPA CLI startup; do not combine them with this persistent-service benchmark. The result contradicts broad claims of computational superiority, although MCB's separation of structural and relational integrity avoids the dramatic slowdown of the particular independent full-policy SPARQL encoding.

## 4. Published graph anomaly detector: GLADPro

KDD 2025, Yang et al., DOI [10.1145/3711896.3736983](https://doi.org/10.1145/3711896.3736983), official code commit `1f811b9a5b7292d925bf09aa0ab93a2038c3542c`, MIT. Upstream BA-TYPE smoke was completed previously. New experiments use the original model and loss, CPU environment, fixed ordered batches (prevent prototype assignment/batch misalignment), no prototype deletion, typed reified graph adapter with equality represented by shared nodes and schema terms, not raw case IDs, attack recipe, oracle outputs or MCB predictions. Raw literal values not exhaustively represented; no graph explanation localization claim. Normal-only training 120 clean graphs, validation 140, test 140. Two classes in both validation/test; no WL signature collisions/exclusions across primary splits. Three seeds, 15 predeclared epochs. Initial results:

| Seed | ROC-AUC | AP | Balanced accuracy | False authorization /100 | False refusal /40 |
|---|---:|---:|---:|---:|---:|
| 3407 | 0.486625 | 0.708680 | 0.4950 | 1 | 40 |
| 3408 | 0.475125 | 0.714487 | 0.4775 | 22 | 33 |
| 3409 | 0.528500 | 0.743837 | 0.5350 | 83 | 4 |
| Mean | 0.496750 | 0.722334 | 0.5025 | — | — |

Sensitivity analysis defined after observing primary results: two predeclared configurations (64/32, regularization 50; 128/64, regularization 500), candidate epochs 15, 50, 100 for each seed. Checkpoint/config selected exclusively by original validation AUC, AP secondary, earlier epoch/smaller dimensions tie breaks. Classification threshold fitted only to original validation balanced accuracy. Fresh test cohort disjoint from original test groups and colored WL signatures; 140 retained packages, all categories. Test predictions once per selected model. All selected epoch 50; seeds 3407/3408 selected 128/64, seed 3409 selected 64/32.

| Seed | ROC-AUC | AP | Balanced accuracy | False authorization /100 | False refusal /40 |
|---|---:|---:|---:|---:|---:|
| 3407 | 0.515750 | 0.737349 | 0.5150 | 12 | 34 |
| 3408 | 0.578875 | 0.765950 | 0.5925 | 34 | 19 |
| 3409 | 0.552500 | 0.758823 | 0.5225 | 48 | 19 |
| Mean | 0.549042 | 0.754041 | 0.543333 | — | — |

Positive class is defective/anomalous package. AP no-skill prevalence = 100/140 = 0.714286. Bootstrap 1,000 draws resampling 20 held-out parent groups jointly across fixed fitted seeds; conditional descriptive 95% percentile intervals (not population/expert-validity CIs, no refitting): primary AUC [0.487208,0.503501], AP [0.710219,0.732665], balanced accuracy [0.491667,0.515021]; sensitivity AUC [0.538041,0.578172], AP [0.753736,0.777551], balanced accuracy [0.520000,0.568333]. Seed SD and per-seed values in [bootstrap summary](../../results/kais_comparative_final/observed/graph_group_bootstrap.json). Initial and fresh cohorts differ, so the change is not a controlled estimate of effect of epoch budget alone. Learned anomaly detection is not executing a specified policy; training budget remains finite, original headline reproduction not attempted, no general algorithmic superiority claim. No learned localization score vs symbolic witness claim. Runs [47686020297](https://github.com/Fiutten/MouseClaimBench/actions/runs/47686020297) and [47686461976](https://github.com/Fiutten/MouseClaimBench/actions/runs/47686461976), sources `69ec1216c3cd6e7dc5c11d239b0e44483e06cd6c`, `13c4df9fbbed3bf14f12bad49dfbe2b0b003c197`.

## 5. B6 and remaining boundaries

GADTrans (TKDE, 2026 issue; DOI [10.1109/TKDE.2025.3618929](https://doi.org/10.1109/TKDE.2025.3618929)): rechecked entire pinned repository tree `9adb9c8808b663aee0e74348c1bc2461c07a36c2` (not truncated). No license/copying/notice path and no permission statement found in README. Prior evaluation/initialization concerns remain documented. **HOLD — no execution**, no invented substitute or metric. TKDD, KAIS and ICDM works from screening register remain contextual where their tasks do not align; avoid forcing a baseline from each venue. B1/B2/B3/B4/B5 executed within declared scope. Shifty is a preprint-associated engine, not a peer-reviewed baseline. No human validation, independently sourced scientific ground truth, external policy corpus, adaptive adversary, full cross-domain assessment, complete proof/repair fidelity, or independent coauthor review. Trust boundary controls from Phase 3A remain valid observations: coherent forgeries indistinguishable by provided facts are not detectable, not counted as defective test cases here. No new neuroscience predictions or MouseBrainBench overlap.

## 6. Editorial positioning

The editor explicitly requests recent references and comparative baselines. This intervention supplies actual comparative evidence rather than a new set of internal ablations. It does not establish novelty or justify an immediate third submission. The most defensible result is implementation portability of an explicit, bounded claim/evidence profile and a reproducible comparative benchmark, with limitations.

Relevant source-backed positioning to incorporate only into a reviewed revised manuscript: [GLADPro, KDD 2025](https://doi.org/10.1145/3711896.3736983) and [GADTrans, TKDE 2026](https://doi.org/10.1109/TKDE.2025.3618929) detect anomalies rather than apply fixed policies; [Deep Graph Anomaly Detection survey, TKDE 2025](https://doi.org/10.1109/TKDE.2025.3581578) supports task distinctions. [CHEKG, KAIS 2024](https://doi.org/10.1007/s10115-024-02110-w) addresses collaborative domain-specific KG engineering, and [Hmimou et al., Data Science and Engineering 2026 issue/2025 online](https://doi.org/10.1007/s41019-025-00317-7) automated KG-based validation against data policies, so do not claim novelty merely from combining graph representation and policy enforcement. [Fierro, arXiv 2026](https://arxiv.org/abs/2608.15948) is a direct evidence-carrying validation antecedent; arbitrary SPARQL queries remain opaque to its evidence/repair interface at the evaluated release. [Jang et al., KAIS, 4 Dec 2026](https://doi.org/10.1007/s10115-026-02887-y) concerns scientific QA filtering; postdates initial submission, not a missing pre-submission work. [Cheng et al., TKDD 2024](https://dblp.org/rec/journals/tkdd/ChengARWS24.html) survey and [PREM, ICDM 2023](https://doi.org/10.1109/ICDM58522.2023.00157) (node-level GAD) are contextual, not aligned executable policy competitors. Full register of 38 retained records in Phase 1. Do not pad references for venue quotas; exact source metadata/primary-text access gates remain. No manuscript edit or bibliography injection into the submitted version. A reviewed benchmark/resource framing may be viable; an independently reviewed profile or independent policy corpus would materially improve its evidential basis. The article's original scientific validity is not invalidated by an engineering tie, but architecture superiority is unsupported.

## 7. Traceability, defects, and preservation

- Source commits and exact runs above; all experimental runs succeeded. All nine experimental jobs succeeded, including duplicate policy and three sensitivity jobs. Eight initial artifacts were individually verified by archive run [47687198135](https://github.com/Fiutten/MouseClaimBench/actions/runs/47687198135), but aggregation failed with KeyError: seed because sensitivity rows omit seed (each artifact's summary has it). No archives were committed by that failed attempt. Corrected source `72c846312a672b147a25a74b6d7852fd9847b563` joins seed from summary with consistency assertion and includes efficiency artifact. [Corrected archive run 47687311384](https://github.com/Fiutten/MouseClaimBench/actions/runs/47687311384) succeeded: 9 original ZIPs, 9 extracted summaries, 1 bootstrap summary; checks SHA-256, size, ZIP CRC, safe paths and run ID. Verified archive commit `02bb2f2104c30b251d8926ebff284fb511864d74`. No rerun of scientific jobs to repair archive. All original outputs remain durable Git-tracked files.
- User requested all work together rather than repeated approval gates. Corpus, hyperparameters, selection and endpoint design were assistant-authored with no external human review; sensitivity explicitly post-initial-result, fresh test. Original submissions, historical results and code unchanged; manuscript blob `0023b7367b8c00d7533c4dfb0161dbdaf9d5df24`.
- **Final recommendation:** stop this comparative expansion. Do not submit the existing architecture-focused manuscript as a stronger or faster engine. Discuss benchmark/resource reframing and independent profile review with coauthors; if not feasible, do not expend more compute on repetitive synthetic tests. No editorial decision type or identifier was inferred.
