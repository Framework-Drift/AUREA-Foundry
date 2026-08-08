# Foundry Status

## Current phase

Phase 5 real-model pilot protocol frozen / Awaiting independent pre-run review before any inference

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
- The selected model artifact is Apache-2.0, 2,497,280,256 bytes, and stored outside Git under ignored `vault/models/`; its recorded local SHA-256 matches the independently verified upstream LFS SHA-256 `7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5`.
- Supporting runtime `llama.cpp` `b10330` from commit `687e7789271ec1276e3470f158428e11a4f80b6f` is acquired as the portable Windows x64 Vulkan release under ignored `vault/runtime_packages/`; GitHub independently confirms exact asset size 34,146,638 bytes and SHA-256 `b4fcc9a055b8d4e3f2c0c14345c3eff0f5233a163e237979316835a4cc6d02f6`.
- Non-inference runtime checks record the exact executable version and Vulkan enumeration of the local RX 7600. No model was loaded and no corpus case was executed during acquisition.
- Selection research, serious alternatives, hardware/license/runtime reasoning, immutable source identities, acquisition methods, unresolved risks, and no-standing boundary are preserved with the capability records.
- Phase 4 acquisition has passed independent review and is accepted as the first real Foundry capability acquisition. Acquisition remains an identity/provenance fact, not a capability-quality result.
- Phase 5 protocol `PILOT-QWEN3-4B-FOUNDATION-V1` version `1.0.0` freezes the complete pre-result Qwen3-4B pilot contract and is protected by SHA-256 `521fe951f33e90a1112ea793727630666fd2b6558bde7fe666b66a9e9d977462` plus its eventual Git identity.
- The structurally selected SLM case set is all 18 accepted corpus cases, ordered by case ID and revision; no case was selected by expected difficulty or model behavior.
- The candidate-visible interface contains only fixed protocol text plus `case_ref`, `input`, and `context`; evaluator questions, expectations, traps, notes, expected states/values, results, and standing information remain excluded.
- The primary condition is publisher-informed Qwen non-thinking mode with fixed seed `424242`, temperature `0.7`, top-p `0.8`, top-k `20`, min-p `0`, and presence penalty `1.5`. A separate temperature-zero condition changes only temperature, and both conditions require two ordered attempts with zero retries.
- The frozen architecture uses one temporary, loopback-only, single-slot `llama-server` process per condition attempt, disabled prompt caching, 4,096-token context, 256 output-token limit, deterministic request serialization/extraction/assessment, and no persistent service.
- Real-pilot derivation is structurally fixed as validated case → deterministic serialization → generative `PREDICTED` invocation → deterministic `PREDICTED` extraction → deterministic `PREDICTED` assessment. Candidate content cannot upgrade that standing.
- Raw prompt/request/response and server/transport byte surfaces must be preserved before parsing. Normal outputs remain ignored; any completed promoted experiment must copy every cited artifact byte-for-byte into its durable record-relative evidence tree.
- The actual local preflight passed during protocol authoring: model, runtime archive, and `llama-server.exe` sizes and SHA-256 values matched the frozen identities; the executable reported accepted build `10330 (687e77892)` for Windows x86_64; all payload paths remained ignored/untracked.
- Resource measurement is frozen before results: startup/load, per-case and total durations; Windows process PeakWorkingSetSize and PrivateUsage sampling; exact llama.cpp timing/allocation evidence; and explicit `NOT_DETERMINABLE_FROM_RECORD` for peak process-attributable VRAM unless a later reviewed reliable surface exists.
- No dependency was added for the protocol. Standard-library subprocess/HTTP/hash/timing/filesystem support and the existing `jsonschema` dependency are sufficient.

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
- the semantic guard verifies both the deterministic arithmetic and exact upstream/downstream status equality;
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

## Independent Phase 4 acquisition review result

Commit `fa20e981c7a397ff782560d92dc0aa6bfd027af4` was inspected directly rather than accepted from the builder report.

The acquisition is accepted:

- the tracked diff is one coherent commit over seven expected acquisition/status/test files with no model/runtime payload committed;
- the Qwen artifact comes from the publisher-controlled `Qwen/Qwen3-4B-GGUF` repository at immutable revision `bc640142c66e1fdd12af0bd68f40445458f3869b`;
- the exact raw LFS pointer independently confirms SHA-256 `7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5` and size `2497280256` bytes;
- the exact revision carries Apache-2.0 and documents Q4_K_M, 4.0B parameters, 36 layers, native 32,768-token context, and `llama.cpp` support;
- GitHub independently confirms `llama.cpp` release `b10330`, target commit `687e7789271ec1276e3470f158428e11a4f80b6f`, the Windows x64 Vulkan asset, exact byte size `34146638`, and matching release digest;
- the runtime source revision is MIT-licensed;
- the manifest validates under the existing capability-manifest schema, and runtime provenance remains explicitly separate because the current manifest cannot honestly distinguish model artifacts from supporting runtime artifacts;
- `vault/models/` and `vault/runtime_packages/` payload surfaces remain ignored and the acquisition tests refuse tracked model/runtime binary payloads;
- the acquisition records explicitly separate SOURCE-DERIVED, OBSERVED, and INFERENCE claims and do not convert selection or acquisition into standing.

This reviewer cannot independently re-hash ignored local-only payload bytes through the GitHub connector. The builder's recorded local hash/size checks remain experiment-history observations. Phase 5 must therefore perform an integrity preflight on the local model and runtime before inference and refuse execution if their recorded identities do not match.

The selected Qwen card recommends explicit thinking/non-thinking control and publisher-specific sampling settings. The provisional acquisition note's temperature-zero starting value is not itself a ruled pilot configuration. Phase 5 must freeze its prompt/mode/sampling contract before corpus execution, record any deviation from publisher guidance, and avoid post-result tuning.

## Not completed

- The acquired real candidate has not yet been loaded or behaviorally evaluated.
- The acquired runtime has not yet been measured with the model under the pilot workload.
- No real candidate capability experiment has been completed.
- No capability dossier has been created.
- No AUREA integration exists.
- No external AUREA evaluation case has been authored.

## Next phase

Independent pre-run review of the frozen Phase 5 protocol, adapter boundaries, deterministic assessors, preflight, case selection, evidence contract, resource plan, and fires-controls. Do not load Qwen or execute a corpus case until that review accepts the frozen protocol.

If accepted, the next `EXPERIMENT` pass may execute the exact committed protocol without parameter, prompt, case, assessor, timeout, retry, or extraction changes. Any required correction must produce a new reviewed protocol identity before inference.

See `FOUNDRY_BUILD_PATH.md` for the longer gated sequence beyond the next phase.
