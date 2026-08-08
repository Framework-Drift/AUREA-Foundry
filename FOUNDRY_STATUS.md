# Foundry Status

## Current phase

Phase 3 harness corrections implemented / Awaiting independent re-review

## Remote repository

- Remote repository exists.
- Identity: `Framework-Drift/AUREA-Foundry`.
- Visibility: private.
- Default branch: `main`.

## Completed

- Repository created and reconciled to the Git root.
- Repository policy and Foundry build contract established.
- Initial automated Core-boundary guard established.
- Canonical shared agent workflow established in `AGENTS.md`.
- Role-based reviewer/orchestrator instructions established in `REVIEWER.md`.
- Role-based builder instructions established in `BUILDER.md`.
- Post-builder repository inspection is required before the next builder handoff.
- Dependency contract established in `DEPENDENCIES.md`.
- `requirements.txt` pins `jsonschema==4.26.0` as a runtime dependency because the harness validates governed records directly.
- `requirements-dev.txt` includes runtime requirements and currently adds no development-only package.
- Durable operational roadmap established in `FOUNDRY_BUILD_PATH.md`.
- Versioned JSON Schema foundations established for capability manifests, experiment records, derivation chains, capability dossiers, capability-evaluation cases, and AUREA evaluation cases.
- The AUREA evaluation-case schema remains anchored to the live Ruling 77 runner field surface without copying its governed path or fact vocabularies.
- Schema validation uses the real Draft 2020-12 `jsonschema` validator while retaining separate semantic fires-controls for cross-step derivation properties.
- Pre-acquisition manifests can record an explicit unresolved hash without fabrication; acquired artifacts require a concrete hash.
- Completed experiments require nonempty derivation and repeatability provenance.
- Planned experiments require unresolved start/completion timestamps, empty result collections, and absence of derivation/repeatability claims.
- The schema foundation's corrective passes were independently reviewed and accepted for corpus authoring.
- Candidate capability-evaluation corpus `aurea-foundry-candidate-capability-evaluation` version `1.0.0` contains 18 original, individually inspectable JSON cases.
- The corpus covers grounded extraction, missing information, explicit unknowns, ambiguity, underdetermination, appropriate abstention, instruction/schema adherence, provenance/derivation fidelity, and objectively checkable reasoning or transformation.
- Ten cases require an explicit non-present or abstention state, including enforceable fabrication traps; eight require a present, objectively checkable answer.
- Corpus provenance, source-derived design influences, Foundry-authored decisions, licensing status, revision policy, and measurement exclusions are recorded with the corpus.
- Corpus tests use the real Draft 2020-12 validator and retain separate negative and fires-control witnesses for non-vacuity, fabrication traps, uniqueness, state coverage, authority-field exclusion, and separation from Ruling 77 AUREA evaluation cases.
- `CEC-FOUNDATION-016` revision 2 preserves `SOURCE_DERIVED` standing through its deterministic multiplication and retains ordered source/operation derivation references.
- The corrected initial capability-evaluation corpus has passed independent re-review and is accepted for harness consumption.
- Phase 3 harness `0.2.0` provides a structurally controlled adapter derivation policy for deterministic/inherited and generative/predicted operations; candidate output cannot assign this classification.
- Candidate requests contain only the case reference, input, and context. Synthetic fixture mode is closed test orchestration on adapter construction rather than candidate-visible metadata.
- The semantic derivation guard rejects deterministic invention of a new evidence-bearing status even when all later output/status declarations are mutated consistently.
- Synthetic artifact version `0.2.0` has a refreshed SHA-256 identity, and completed experiment `EXP-SYNTHETIC-HARNESS-PROOF-001` is promoted as revision 2 after two measured attempts.
- Every promoted `observed_output_ref` resolves to one of six exact durable raw-observation files under the proof's `records/raw-observations/` tree; normal `outputs/` remain ignored.
- Phase 3 still provides explicit output, abstention, and failure paths, deterministic assessment, governed manifest/experiment/derivation records, two-attempt repeatability, and runtime schema validation.
- `jsonschema==4.26.0` remains the current PyPI release as independently rechecked during Phase 3 review; no additional runtime package was introduced.

## Independent schema re-review result

Commit `dc3b35bb127e655ecb917d8f567fff621dae7911` was inspected directly rather than accepted from the builder report.

The PLANNED lifecycle correction is structurally coherent:

- `started_at` and `completed_at` must use the explicit missing-state structure;
- `measurements`, `case_results`, `failures`, and `abstentions` must be empty;
- `derivation_chain_refs` and `repeatability` remain forbidden;
- forcing tests cover concrete timestamps and each nonempty result collection using the real Draft 2020-12 validator.

`RUNNING`, `FAILED`, and `ABSTAINED` experiment lifecycle semantics remain deliberately unresolved. They are carried to the harness/experiment phase that actually needs them.

## Independent corpus review result

Commit `c676448fc34da783b9caecb1e2ded9fa1230313e` was inspected directly rather than accepted from the builder report. That review found one derivation-standing omission in `CEC-FOUNDATION-016` and required a narrow correction.

Commit `df07611337d326b5a6474d2aa417cbbbc3cb7bb4` was then independently re-reviewed and accepted:

- the case revision increments from 1 to 2;
- expected output retains value `28`, ordered derivation references, and upstream `SOURCE_DERIVED` epistemic status;
- the semantic guard verifies the deterministic arithmetic and exact upstream/downstream status equality;
- a deliberate mutation to `VERIFIED` fires the guard;
- no schema, dependency, category-balance, information-state-balance, model, runtime, harness, experiment, or Core change was introduced by the correction.

## Independent Phase 3 harness review result

Commit `a3f832434df79142a9640b3284ae00139b171956` was inspected directly rather than accepted from the builder report.

The synthetic proof itself is coherent at its narrow scope: evaluator expectations are excluded from the ordinary top-level case projection, exact raw-output strings are persisted before assessment, output/abstention/failure remain distinct, the local synthetic manifest uses a real local artifact/hash path, the proof records two measured attempts, and the dependency move for `jsonschema==4.26.0` is justified.

Three corrections are required before the harness is safe for a real generative capability:

1. **Adapter epistemic/operation classification is hard-coded to deterministic.** `build_derivation_chain` records every adapter invocation as `operation_kind = DETERMINISTIC`, and a normal output inherits the source status. That is valid for the synthetic fixture but would misrepresent a generative model. The reusable adapter/harness contract needs a structurally controlled way to classify the capability operation without allowing the candidate model to assign its own standing. The derivation semantic guard must also reject a deterministic downstream status upgrade even if every later step is mutated consistently with that upgrade.

2. **Candidate-visible execution metadata is an unrestricted side channel.** `build_candidate_request` excludes evaluator-only case fields at the top level, but accepts an arbitrary `execution_metadata` mapping and forwards it to the candidate. Evaluator answers could therefore be reintroduced through that mapping. Candidate-visible execution metadata needs a closed/typed allowlist or equivalent structural mechanism. Synthetic fixture control such as `fixture_mode` should not create a general evaluator-data escape hatch. Add forcing witnesses for nested evaluator-only leakage.

3. **The promoted completed experiment does not retain its raw evidence durably.** `experiment-record.v1.json` contains `observed_output_ref` values such as `raw-observations/OBS-...json`, but those raw observations exist only under the ignored `outputs/` surface and were not promoted with the committed experiment. The durable proof record therefore cannot resolve the raw evidence it cites. Normal generated outputs should remain ignored, but deliberate promotion of a completed proof must include the exact referenced raw observations (or another schema-consistent durable evidence mechanism) and tests must prove every promoted `observed_output_ref` resolves to the promoted evidence set.

These findings block Phase 4. They do not invalidate the synthetic measurements already recorded; they show that the reusable harness boundary is not yet ready to represent a real model honestly.

## Phase 3 corrective implementation

The requested corrective pass now addresses all three findings without selecting or acquiring a real model:

1. Trusted adapter configuration supplies either `DETERMINISTIC`/inherit-source or `GENERATIVE`/`PREDICTED` derivation behavior. The candidate response has no epistemic-classification field. A generative witness and a consistent multi-step deterministic-upgrade witness exercise both sides of the boundary.
2. The unrestricted `execution_metadata` field has been removed from `CandidateRequest`. Closed `FixtureMode` values configure only the synthetic adapter instance, and nested evaluator-answer injection witnesses are rejected structurally.
3. The regenerated revision-2 proof promotes its six raw observations without parsing or reconstruction. Resolution, Git-ignore, and exact whitespace/newline preservation controls cover the durable evidence surface.

This corrective implementation awaits independent re-review before Phase 4 begins.

## Not completed

- Phase 3 has not yet been accepted for real capability acquisition.
- No real candidate capability acquired.
- No model selected.
- No evaluated real runtime selected.
- No real candidate capability experiment run.
- No dossiers created.
- No AUREA integration exists.
- No real candidate manifest, dossier, or external AUREA evaluation case authored.

## Next phase

Independently re-review the Phase 3 corrective commit and its durable proof evidence. Begin `CAPABILITY_ACQUISITION` only after that review accepts the corrected Phase 3 gate.

See `FOUNDRY_BUILD_PATH.md` for the longer gated sequence beyond the next phase.
