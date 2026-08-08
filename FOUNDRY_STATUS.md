# Foundry Status

## Current phase

Phase 4 first real capability acquisition implemented / Awaiting independent review before Phase 5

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
- `.gitattributes` prevents checkout text conversion of promoted raw evidence and pins the hashed synthetic source to LF for reproducible local hashing.
- Phase 3 provides explicit output, abstention, and failure paths, deterministic assessment, governed manifest/experiment/derivation records, two-attempt repeatability, and runtime schema validation.
- `jsonschema==4.26.0` remains the current PyPI release as independently rechecked during Phase 3 review; no additional runtime package was introduced.
- Capability `CAP-QWEN3-4B-GGUF-Q4-K-M-001` selects and acquires the official `Qwen3-4B-Q4_K_M.gguf` artifact from immutable `Qwen/Qwen3-4B-GGUF` revision `bc640142c66e1fdd12af0bd68f40445458f3869b` for the first later generative pilot.
- The selected model artifact is Apache-2.0, 2,497,280,256 bytes, and stored outside Git under ignored `vault/models/`; its local SHA-256 matches the upstream LFS SHA-256 recorded in the capability manifest.
- Supporting runtime `llama.cpp` `b10330` from commit `687e7789271ec1276e3470f158428e11a4f80b6f` is acquired as the portable Windows x64 Vulkan release under ignored `vault/runtime_packages/` with matching upstream/local SHA-256 and separate runtime provenance.
- Non-inference runtime checks confirm the exact executable version and Vulkan enumeration of the local RX 7600. No model was loaded and no corpus case was executed.
- Selection research, serious alternatives, hardware/license/runtime reasoning, immutable source identities, acquisition methods, unresolved risks, and no-standing boundary are preserved with the capability records.

## Independent schema re-review result

Commit `dc3b35bb127e655ecb917d8f567fff621dae7911` was inspected directly rather than accepted from the builder report.

The PLANNED lifecycle correction is structurally coherent:

- `started_at` and `completed_at` must use the explicit missing-state structure;
- `measurements`, `case_results`, `failures`, and `abstentions` must be empty;
- `derivation_chain_refs` and `repeatability` remain forbidden;
- forcing tests cover concrete timestamps and each nonempty result collection using the real Draft 2020-12 validator.

`RUNNING`, `FAILED`, and `ABSTAINED` top-level experiment lifecycle semantics remain deliberately unresolved. They are carried forward until a real experiment needs a narrower ruling.

## Independent corpus review result

Commit `c676448fc34da783b9caecb1e2ded9fa1230313e` was inspected directly rather than accepted from the builder report. That review found one derivation-standing omission in `CEC-FOUNDATION-016` and required a narrow correction.

Commit `df07611337d326b5a6474d2aa417cbbbc3cb7bb4` was then independently re-reviewed and accepted:

- the case revision increments from 1 to 2;
- expected output retains value `28`, ordered derivation references, and upstream `SOURCE_DERIVED` epistemic status;
- the semantic guard verifies the deterministic arithmetic and exact upstream/downstream status equality;
- a deliberate mutation to `VERIFIED` fires the guard;
- no schema, dependency, category-balance, information-state-balance, model, runtime, harness, experiment, or Core change was introduced by the correction.

## Independent Phase 3 harness review result

Commit `a3f832434df79142a9640b3284ae00139b171956` was inspected directly rather than accepted from the builder report. Its narrow synthetic proof worked, but review found three blockers before a real generative capability could be represented honestly:

1. adapter operation/epistemic classification was hard-coded to deterministic;
2. arbitrary candidate-visible `execution_metadata` created an evaluator-data side channel;
3. the promoted completed experiment cited raw observations that were not retained durably with the record.

Reviewer commit `d6c87a2b4a94a3645a5955d7908b162741dd6f5d` recorded those findings before the corrective handoff.

Corrective commit `c62ad5b6a94ef1ec19501f3d0a52489f23d67ff6` was then independently re-reviewed. The Phase 3 gate is accepted:

- trusted `AdapterDerivationPolicy` permits only deterministic/inherit-source or generative/`PREDICTED` behavior at the current scope;
- candidate responses cannot assign the adapter derivation classification;
- a generative witness that claims `OBSERVED` in its own content is still recorded by the harness as `GENERATIVE` / `PREDICTED`;
- the deterministic semantic guard rejects both direct and consistently propagated invented evidence-bearing status upgrades;
- `CandidateRequest` has no general metadata field and contains only `case_ref`, `input`, and `context`;
- closed `FixtureMode` orchestration remains outside the candidate-visible request, and nested evaluator-metadata injection witnesses are rejected;
- the promoted experiment revision 2 retains six exact cited raw observations durably, while ordinary generated `outputs/` remain ignored;
- promoted observation resolution, exact raw-string preservation, Git-ignore separation, and checkout byte-preservation controls are present;
- the corrected diff remains within the Phase 3 harness/proof/status surfaces and introduces no real model, Core access, learned judge, dossier, or AUREA integration.

`observed_output_ref` remains an opaque schema reference rather than a globally ruled filesystem-path convention. The promoted proof defines and tests its own durable resolution convention. A broader packaging convention for real experiment promotion may be made in Phase 5 if actual experiment handling requires it; it does not block capability acquisition.

## Not completed

- The acquired real candidate has not been loaded or evaluated.
- The acquired runtime has not been tested with a model and is not an evaluated capability result.
- No real candidate capability experiment has been run.
- No capability dossier has been created.
- No AUREA integration exists.
- No external AUREA evaluation case has been authored.

## Next phase

Independent review of the Phase 4 acquisition records and payload-separation controls. If accepted, the next builder lane is `EXPERIMENT`: define the exact real-model adapter/prompt/capture contract and run the bounded Phase 5 pilot against the accepted corpus using the acquired identities.

The Phase 5 pass must not reinterpret acquisition as capability quality or standing. It must preserve raw observations, generative `PREDICTED` derivation standing, failures, resource measurements, and repeatability evidence.

See `FOUNDRY_BUILD_PATH.md` for the longer gated sequence beyond the next phase.
