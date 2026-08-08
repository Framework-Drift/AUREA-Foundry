# Foundry Status

## Current phase

Initial capability-evaluation corpus correction implemented / Independent re-review pending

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

## Independent schema re-review result

Commit `dc3b35bb127e655ecb917d8f567fff621dae7911` was inspected directly rather than accepted from the builder report.

The PLANNED lifecycle correction is structurally coherent:

- `started_at` and `completed_at` must use the explicit missing-state structure;
- `measurements`, `case_results`, `failures`, and `abstentions` must be empty;
- `derivation_chain_refs` and `repeatability` remain forbidden;
- forcing tests cover concrete timestamps and each nonempty result collection using the real Draft 2020-12 validator.

`RUNNING`, `FAILED`, and `ABSTAINED` experiment lifecycle semantics remain deliberately unresolved. They do not block corpus authoring and are carried to the harness/experiment phase that actually needs them.

## Independent corpus review finding

Commit `c676448fc34da783b9caecb1e2ded9fa1230313e` was inspected directly rather than accepted from the builder report.

The corpus is broadly coherent, but `CEC-FOUNDATION-016` does not yet test the full Foundry derivation rule. It requires the deterministic result to preserve the source and operation references, but it does not require the output to preserve the source's epistemic status. A capability could therefore return the correct value and derivation references while silently upgrading a `SOURCE_DERIVED` input into stronger standing and still pass the case.

The correction should keep the case objectively checkable while requiring the deterministic downstream result to retain the upstream epistemic status. Because this is a semantic change to an existing case, its case `revision` must increment under the corpus revision policy. A forcing test should make the inheritance requirement non-vacuous.

The narrow correction is now implemented:

- `CEC-FOUNDATION-016` revision 2 requires the downstream value, ordered derivation references, and `SOURCE_DERIVED` epistemic status;
- a semantic guard checks the multiplication result and exact upstream/downstream status equality;
- a deliberate mutation to invented stronger status `VERIFIED` fires the guard;
- corpus category and information-state balance are unchanged;
- the existing capability-evaluation schema already supports the representation, so no schema or dependency change was required.

## Not completed

- The corrected initial capability-evaluation corpus has not yet passed independent re-review for harness consumption.
- No capability acquired.
- No model selected.
- No evaluated runtime selected.
- No execution harness built.
- No experiments run.
- No dossiers created.
- No AUREA integration exists.
- No real manifest, experiment, derivation, dossier, or external AUREA evaluation case authored.

## Next phase

Independently re-review the `CEC-FOUNDATION-016` revision 2 derivation-standing correction and its forcing test. Begin `EXPERIMENT` harness work only after that review accepts the corpus.

See `FOUNDRY_BUILD_PATH.md` for the longer gated sequence beyond the next phase.
