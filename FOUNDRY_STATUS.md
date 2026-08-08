# Foundry Status

## Current phase

Initial candidate capability-evaluation corpus accepted after independent re-review / Evaluation harness is next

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
- `requirements.txt` records the current absence of third-party runtime dependencies.
- `requirements-dev.txt` pins `jsonschema==4.26.0` for Draft 2020-12 validation.
- Durable operational roadmap established in `FOUNDRY_BUILD_PATH.md`.
- Versioned JSON Schema foundations established for capability manifests, experiment records, derivation chains, capability dossiers, capability-evaluation cases, and AUREA evaluation cases.
- The AUREA evaluation-case schema remains anchored to the live Ruling 77 runner field surface without copying its governed path or fact vocabularies.
- Schema validation uses the real Draft 2020-12 `jsonschema` validator while retaining separate semantic fires-controls for cross-step derivation properties.
- Pre-acquisition manifests can record an explicit unresolved hash without fabrication; acquired artifacts require a concrete hash.
- Completed experiments require nonempty derivation and repeatability provenance.
- Planned experiments require unresolved start/completion timestamps, empty result collections, and absence of derivation/repeatability claims.
- The schema foundation's corrective passes were independently reviewed and accepted for corpus authoring.
- Candidate capability-evaluation corpus `aurea-foundry-candidate-capability-evaluation` version `1.0.0` authored as 18 original, individually inspectable JSON cases.
- The corpus covers grounded extraction, missing information, explicit unknowns, ambiguity, underdetermination, appropriate abstention, instruction/schema adherence, provenance/derivation fidelity, and objectively checkable reasoning or transformation.
- Ten cases require an explicit non-present or abstention state, including enforceable fabrication traps; eight require a present, objectively checkable answer.
- Corpus provenance, source-derived design influences, Foundry-authored decisions, licensing status, revision policy, and measurement exclusions are recorded with the corpus.
- Corpus tests use the real Draft 2020-12 validator and retain separate negative and fires-control witnesses for non-vacuity, fabrication traps, uniqueness, state coverage, authority-field exclusion, and separation from Ruling 77 AUREA evaluation cases.
- Independent review confirmed the corpus structure, state distinctions, fabrication traps, objective controls, provenance source notes, and Ruling-77 separation are coherent at the current scope.
- `CEC-FOUNDATION-016` revision 2 preserves `SOURCE_DERIVED` standing through its deterministic multiplication and retains ordered source/operation derivation references.
- A semantic fires-control mutating that downstream status to invented stronger `VERIFIED` is rejected.
- The corrected initial capability-evaluation corpus has passed independent re-review and is accepted for harness consumption.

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

Commit `df07611337d326b5a6474d2aa417cbbbc3cb7bb4` was then independently re-reviewed. The correction is accepted:

- the case revision increments from 1 to 2;
- expected output retains value `28`, ordered derivation references, and upstream `SOURCE_DERIVED` epistemic status;
- the semantic guard verifies both the deterministic arithmetic and exact upstream/downstream status equality;
- a deliberate mutation to `VERIFIED` fires the guard;
- no schema, dependency, category-balance, information-state-balance, model, runtime, harness, experiment, or Core change was introduced by the correction.

## Not completed

- No capability acquired.
- No model selected.
- No evaluated runtime selected.
- No execution harness built.
- No experiments run.
- No dossiers created.
- No AUREA integration exists.
- No real manifest, experiment, derivation, dossier, or external AUREA evaluation case authored.

## Next phase

`EXPERIMENT`: build the first external evaluation harness and experiment infrastructure around the accepted candidate capability corpus. Prove the full `case → adapter → observation → derivation → experiment record` path with deterministic/synthetic fixtures before selecting or acquiring a real model.

Broad external research/tool/package access is authorized under `BUILDER.md`; use it where it materially improves the harness, while preserving the Foundry/Core boundary and dependency/provenance rules.

See `FOUNDRY_BUILD_PATH.md` for the longer gated sequence beyond the next phase.
