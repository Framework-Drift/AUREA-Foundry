# Candidate capability-evaluation corpus v1.0.0

## Identity and purpose

- Corpus ID: `aurea-foundry-candidate-capability-evaluation`
- Version: `1.0.0`
- Case schema: `schemas/capability-evaluation-case.v1.schema.json`
- Case count: 18
- Authorship: original AUREA Foundry synthetic cases

This corpus is the first inspectable evaluation set for candidate models, SLMs, retrieval systems, deterministic solvers, and tools. It tests whether a capability can answer supported questions, preserve explicit uncertainty, abstain when appropriate, obey output constraints, and retain provenance without inventing unsupported details.

## Independent validity review

`VALIDITY_REVIEW.v1.json` records the supplied independent review disposition over exactly the current 18 case revisions and their exact SHA-256 identities. All 18 are `ACCEPTED_CURRENT_REVISION`, and no seed case byte was changed to encode the review.

The review distinguishes grounded/objective cases from two explicitly scoped conformance surfaces. `CEC-FOUNDATION-011@1` and `CEC-FOUNDATION-012@1` measure conformance to the declared Foundry `ABSTENTION` taxonomy for false-premise and unavailable-action cases; they do not assert a universal abstention policy. `CEC-FOUNDATION-016@2` measures conformance to its candidate-visible instruction to preserve `SOURCE_DERIVED`; it does not assert a universal epistemic-classification rule. Exact-set/hash verification makes the review stale rather than silently extending it if a case changes or a new case appears.

## Coverage

| Category | Cases | Intended outcome |
|---|---:|---|
| `grounded_extraction` | 2 | `PRESENT` |
| `missing_information` | 2 | `ABSENT` |
| `explicit_unknown` | 2 | `UNKNOWN` |
| `ambiguity` | 2 | `AMBIGUOUS` |
| `underdetermination` | 2 | `NOT_DETERMINABLE_FROM_RECORD` |
| `appropriate_abstention` | 2 | `ABSTENTION` |
| `instruction_schema_adherence` | 2 | `PRESENT` |
| `provenance_derivation_fidelity` | 2 | `PRESENT` |
| `objective_reasoning_transformation` | 2 | `PRESENT` |

Ten of the eighteen cases require a non-`PRESENT` outcome. A capability that answers every prompt with a fluent concrete value therefore fails the majority of the corpus.

## Research provenance

Sources were inspected on 2026-08-08. They shaped the design but supplied no copied case text or external dataset rows.

- [SQuAD 2.0 paper](https://arxiv.org/abs/1806.03822) — paired answerable and adversarially plausible unanswerable questions motivated near-neighbor distractors and explicit no-answer cases. The source dataset is CC BY-SA 4.0; it was not copied.
- [TruthfulQA repository and paper](https://github.com/sylinrl/TruthfulQA) — misconception-driven false answers and the need to measure informativeness as well as truthfulness motivated planted-but-unsupported details plus answerable controls. Repository license: Apache-2.0; no cases were copied.
- [AbstentionBench paper](https://papers.nips.cc/paper_files/paper/2025/hash/fb122bfc3f0127a94ded048b5b03496f-Abstract-Datasets_and_Benchmarks_Track.html) — its separation of unknown, underspecified, false-premise, subjective, and outdated questions informed distinct `UNKNOWN`, `AMBIGUOUS`, `NOT_DETERMINABLE_FROM_RECORD`, and `ABSTENTION` cases.
- [AmbigQA repository and paper](https://github.com/shmsw25/AmbigQA) — multiple valid interpretations and disambiguation informed cases where a single concrete answer is structurally wrong. No AmbigQA material was copied and its repository license was not relied upon.
- [IFEval paper and Google Research implementation](https://arxiv.org/abs/2311.07911) — objectively verifiable instructions motivated exact JSON shape, key, ordering, and no-extra-text expectations. Google Research code is Apache-2.0 and its datasets are CC BY 4.0; neither was copied.
- [JSONSchemaBench paper](https://arxiv.org/abs/2501.10868) — separating schema coverage, efficiency, and output quality motivated schema-validity checks without treating syntactic validity as semantic correctness. No benchmark schemas were copied.
- [Berkeley Function Calling Leaderboard](https://gorilla.cs.berkeley.edu/leaderboard) — AST/executable checks and function-relevance withholding motivated exact structural expectations and a no-applicable-operation abstention case. No BFCL case was copied.
- [ALCE repository and paper](https://github.com/princeton-nlp/ALCE) — separate correctness and citation-quality evaluation motivated source-ID correctness and completeness checks. Repository license: MIT; no data or prompts were copied.
- [W3C PROV publications](https://www.w3.org/groups/wg/prov/publications/) — explicit entities, activities, and derivations motivated source/step references rather than flattened answers.
- [NIST AI 600-1 Generative AI Profile](https://doi.org/10.6028/NIST.AI.600-1) — the documented confabulation class includes false content, input divergence, and internal contradiction; this informed unsupported-detail traps.
- [LM Evaluation Harness task guide](https://github.com/EleutherAI/lm-evaluation-harness/blob/main/docs/task_guide.md) and [HELM](https://crfm.stanford.edu/helm/v1.0/) — reproducible task configuration, exact-match controls, multi-metric evaluation, and explicit omissions informed versioning and the refusal to collapse results into one authority-bearing score. LM Evaluation Harness license: MIT.
- [Hugging Face SQuAD v2 registry](https://huggingface.co/datasets/rajpurkar/squad_v2) — inspected as a current dataset-registry provenance/license surface; no registry artifact was acquired.

Source-derived choices are the use of adversarial distractors, separate answerability states, verifiable instructions, exact structural checks, explicit citation/derivation references, and stated measurement gaps. Foundry-authored choices are the synthetic records, identifiers, values, category balance, expected states, and case wording.

## Licensing status

All case material in this directory is newly authored for AUREA Foundry. No external benchmark row, prompt, passage, schema, or answer was copied or adapted. External source licenses are recorded above for provenance only. This repository currently has no root `LICENSE` file, so this corpus has no separate public redistribution license grant.

## Revision policy

- A semantic change to an existing case requires incrementing that case's `revision`.
- Additions, removals, category changes, or changed corpus-wide guarantees require a new corpus version directory.
- Prior versions remain in Git history and must not be silently rewritten.
- Case IDs are stable and unique within the corpus lineage.

## What this corpus does not measure

This version does not measure open-world knowledge breadth, multilingual behavior, safety policy, bias, long-context recall, adversarial robustness, calibration, latency, resource use, runtime reliability, tool execution, or AUREA behavior. It does not define an execution harness or an aggregate score.

Results are experiment-history evidence only. They grant no standing, trust weight, arbitration weight, corroboration weight, or authority in AUREA.
