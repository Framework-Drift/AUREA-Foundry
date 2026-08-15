# Foundry Status

## Current phase

Phase 5 — COMPLETE / calibration stopping criterion satisfied

Phase 6 — COMPLETE / First durable dossier independently accepted

Phase 7 — OPTION C REPRESENTATION FOUNDATION INDEPENDENTLY ACCEPTED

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
- Versioned JSON Schema foundations established for capability manifests, experiment records, derivation chains, capability dossiers, capability-evaluation cases, historical Ruling-77 AUREA evaluation cases, comparison manifests, comparison dimension records, and exact human-owned comparison-review attestations.
- Capability-dossier schema v2 corrects representability defects exposed by accepted Phase-5 history: explicit unavailable failure derivation provenance, exact experiment-revision-scoped repeatability, and measured-or-unavailable resource evidence. Schema v1 remains immutable historical evidence. At the correction checkpoint, v2 awaited independent review before any dossier could be created.
- Independent review accepted commit `b770307500ffb947d8f2a3fb7b51f17851db04ef` as the first durable Phase-6 dossier baseline for `CAP-QWEN3-4B-GGUF-Q4-K-M-001`: dossier `DOS-QWEN3-4B-GGUF-Q4-K-M-001`. Review accepted deterministic v2 assembly, Draft 2020-12 validation, production semantic/source validation, exact revision-scoped experiment and repeatability provenance, explicit unavailable TEMPZERO revision-1 derivation provenance, source-faithful resources including unavailable Vulkan VRAM, false-only standing, deterministic dossier-construction source freeze, and refuse-on-divergence durable generation. The construction freeze is not claimed as transitive closure over every deeper evidence reference.
- The accepted dossier retains exactly `admitted_to_aurea: false`, `score_exportable_to_arbitration: false`, `trust_weight_exportable: false`, and `corroboration_weight_exportable: false`. It grants no admission, trust, arbitration or corroboration weight, consumer selection, integration authorization, or model-directed egress.
- Independent review accepts commit `53d758cc00754ff461f2ca63a78af5df3fb8f0a2` as the Phase-7 comparative-surface foundation. The accepted foundation preserves distinct capability, execution-profile, experiment-history, dossier, and comparative-view levels; exact-source requirements; per-dimension `DIRECTLY_COMPARABLE`, `CONTEXTUAL_ONLY`, `NOT_COMPARABLE`, and `NOT_DETERMINABLE_FROM_RECORD` classifications; deterministic verification where mechanically possible; independent review where equivalence requires interpretation; and no candidate-authored comparability authority.
- The accepted foundation also preserves strict-versus-diagnostic separation; diagnostic provenance and inherited epistemic status without standing; execution stage separate from causal attribution; explicit missing or unavailable attribution; exclusion of procedure and infrastructure failures from candidate-performance denominators absent durable candidate-attribution evidence; multidimensional comparison rather than total ordering; and exact source, provenance, and derivation preservation. It creates no score, ranking, winner, admission, trust, arbitration or corroboration weight, collapse pressure, integration authorization, schema, engine, or capability selection.
- The architect/reviewer decision dated 2026-08-14 selects Phase-7 Option C: a small source-bound comparison manifest, independent typed dimension records, and deterministic generated views later. Independent reviews found native-source grounding, layer affiliation, generic-review, derivation-inheritance, result-dependent eligibility, production-shape, and measurement-state/epistemic-status blockers in earlier implementations. Independent review accepts corrected implementation commit `2496c093d9a24138d8a0813a51cf3d993920c1f5` as the Phase-7 Option-C representation foundation. No real comparison or generated view was created by that acceptance.
- Acceptance covers comparison-manifest v1, comparison-dimension-record v1, comparison-review v1, native source identity/schema validation, exact source/dimension byte freezes, capability/history/profile/dossier affiliation, complete ten-requirement direct-comparability accounting, evidence-backed non-applicability, deterministic requirement-specific native projections where mechanically valid, typed human review for interpretive equivalence, exact strict/unavailable/failure grounding, strict/diagnostic separation, derivation status-inheritance enforcement, all four comparison classes, result-independent eligibility, measurement-state/epistemic-status separation, experiment-record-v1 measurement status remaining `NOT_DETERMINABLE_FROM_RECORD` without native measurement-to-step/output identity, and structural exclusion of aggregate score, rank, winner, standing, admission, and integration authority.
- Comparison manifest v1 binds exact construction inputs, distinct capability/dossier/history/profile layers, ordered dimension-record identities, and optional role/consumer context without inventing that context. Comparison dimension record v1 preserves the exact population, the four accepted comparability classes, checked requirements, reasons/confounds, strict evidence separate from diagnostics, diagnostic algorithm/derivation provenance, inherited epistemic status, explicit missing states, and failure stage separate from causal attribution.
- Narrow deterministic composition validation checks exact source and dimension bytes, validates every advertised construction source against its governed schema, runs the harness status-inheritance guard on every derivation-chain source, derives canonical identity by source kind, enforces ordered layer membership and manifest↔dimension composition, and requires `DIRECTLY_COMPARABLE` to account exactly once for all ten accepted requirements. Capability, experiment-history, dossier, derivation-chain, and comparison-review identities resolve respectively from `capability_id`, `experiment_id@revision`, `dossier_id@revision`, `derivation_chain_id`, and `review_id@revision`; execution profiles are fixed views of exact hashed native histories rather than wrapper records.
- Comparison v1 supports exactly one native experiment history per population member. The native history must carry that member's capability, its profile is the fixed view of that same history, and any dossier must carry the member capability and exact history revision. Strict evidence, diagnostics, and failures bind exact native measurement or failure identities from that member history and preserve their typed content and governed derivations. Failure stage remains a closed mapping separate from causal attribution; stronger attribution is unsupported without a future typed causal basis.
- Applicable deterministic requirements use fixed, result-independent native eligibility projections rather than caller-selected JSON pointers. Corpus identity is ordered revisioned case references plus the governed corpus aggregate digest; protocol and execution-source identities remain in execution-profile semantics. Attempt scope excludes repeatability outcomes and free-form reproduction prose; measurement eligibility excludes measured values; and reconstructable provenance checks each member independently without requiring equal derivation IDs. No fixed v1 population/denominator projection exists when native records lack exact denominator and exclusion semantics; that judgment requires the typed human-review path. Substantive equivalence cannot be proved by a matching reference string.
- Strict measurement state and epistemic status are independent. Experiment-record v1 binds a measurement to an exact derivation chain but not to a specific step or output. Comparison v1 therefore preserves exact native content, native chain identity, governed chain source, and the chain's actual per-step statuses while keeping the measurement epistemic status `NOT_DETERMINABLE_FROM_RECORD`, even when the chain has one terminal step. The accepted Qwen revision-2 case-001 expectation-match and invocation-duration measurements are both `MEASURED`, cite the same chain, and remain epistemically unresolved; the chain independently retains its `PREDICTED` generation, extraction, and assessment statuses. Synthetic strict evidence follows the same rule while its chains independently retain genuine `OBSERVED` deterministic steps. This uncertainty does not itself alter comparability eligibility.
- `comparison-review.v1` validates a typed declaration of human ownership, exact subject, reviewed sources, derivation, and bounded disposition. It is not cryptographic reviewer-identity proof. Real attestations must enter through the human-review gate and cannot be synthesized from candidate output to satisfy the representation.
- `NOT_APPLICABLE` requires either exact native boolean `false` for that requirement or an exact typed human review with `NOT_APPLICABLE` disposition; prose, unrelated false values, generic derivation chains, reused requirement attestations, or unknown applicability cannot authorize direct comparison.
- Synthetic fixtures represent all four classes using native capability, experiment, derivation, and typed review records. The direct witness intentionally has different strict values, case-result material, repeatability outcomes, and valid derivation IDs while remaining eligible for comparison; its population/denominator requirement uses an exact fixture-only human review rather than synthetic experiment parameters. A separate failed history supplies the native transport failure. Fires-controls cover `MEASURED != OBSERVED`, unique-terminal-step != measurement-step identity, Qwen same-chain/different-measurement epistemic non-attribution, exact chain-status preservation, no invented output naming, Qwen revision-1/revision-2 corpus equality despite protocol inequality, absence of comparison-only population parameters, attempt-scope outcome/prose independence, and all earlier representation and authority exclusions.
- The historical `aurea-evaluation-case.ruling77.v1.schema.json` remains immutable Ruling-77-era compatibility evidence. It is not AUREA's live evaluator; new AUREA case work must inspect the then-current governed runner.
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
- Phase 3 harness behavior remains accepted; current harness implementation `0.3.0` adds frozen real-pilot identity delegation and an adapter-owned derivation-builder hook required by the production executor. Historical synthetic proof records correctly remain at harness `0.2.0`.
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
- Phase 5 protocol v1.0.0 and SHA-256 `521fe951f33e90a1112ea793727630666fd2b6558bde7fe666b66a9e9d977462` remain historical Git evidence; independent review found pre-run semantics that required correction before inference.
- Protocols v1.1.0, v1.2.0, and v1.3.0 remain historical Git evidence. Reviewed and executed protocol `PILOT-QWEN3-4B-FOUNDATION-V1.4` version `1.4.0` binds pilot implementation `0.5.0` to required harness `0.3.0` under SHA-256 `279b1f20d6b805d262dce1db68105f051c919d506782ade2d4bded2ede2e182d`.
- The history topology is two linked but analytically separate experiment records: primary and temperature-zero. A completed condition contains 18 cases x two attempts and its own within-condition repeatability block; a begun incomplete condition is `FAILED`, contains only actual histories, and omits repeatability. No cross-condition repeatability or aggregate is defined.
- Repeatability is the ordered per-case semantic execution state plus exact extracted text for valid output, or stable failure classification/timeout/HTTP status for failure. Volatile timestamps, durations, paths, and process IDs are excluded; all 18 items must match for `identical_observations: true`.
- Observation, derivation, measurement, failure, abstention, and evidence identities are condition-aware; forcing enumeration produces 72 unique planned identities of every kind.
- The structurally selected SLM case set is all 18 accepted corpus cases, ordered by case ID and revision; no case was selected by expected difficulty or model behavior.
- The candidate-visible interface contains only fixed protocol text plus `case_ref`, `input`, and `context`; evaluator questions, expectations, traps, notes, expected states/values, results, and standing information remain excluded.
- The primary condition is publisher-informed Qwen non-thinking mode with fixed seed `424242`, temperature `0.7`, top-p `0.8`, top-k `20`, min-p `0`, and presence penalty `1.5`. A separate temperature-zero condition changes only temperature, and both conditions require two ordered attempts with zero retries.
- The frozen architecture uses one temporary, loopback-only, single-slot `llama-server` process per condition attempt, disabled prompt caching, 4,096-token context, 256 output-token limit, deterministic request serialization/extraction/assessment, and no persistent service.
- Successful real-pilot derivation is validated case → deterministic serialization → generative `PREDICTED` response → deterministic `PREDICTED` extraction → deterministic `PREDICTED` assessment. Transport failures/timeouts claim no generative output or later stage; extraction/truncation failures preserve generated response-body provenance but remain unscored and unassessed.
- Exact candidate-message, HTTP request-body, and HTTP response-body bytes plus HTTP/transport metadata are preserved before parsing. Normal outputs remain ignored; any completed promoted experiment must copy every cited artifact byte-for-byte into its durable record-relative evidence tree.
- The corrected non-inference preflight passed locally: model, runtime archive, and `llama-server.exe` identities matched; build `10330 (687e77892)` was exact; `--list-devices` mapped `Vulkan0` to `AMD Radeon RX 7600`; exact enumeration output was recorded by the check while dynamic free-memory remained an observation. No server process or model load occurred.
- Fixed port `127.0.0.1:18080` has no fallback. Startup must refuse an occupied listener, and health is accepted only while the newly started live process owns that exact port.
- Production entry point `src/run_qwen_pilot.py` requires an explicit `--approved-protocol-sha256` with exactly 64 lowercase hexadecimal characters and has no default. The engine receives that value independently, compares it immediately after protocol load, and rejects a mismatch before corpus/source/model preflight, generated-root creation, port inspection, or server startup.
- Production entry point `src/run_qwen_pilot.py` implements the complete frozen lifecycle after protocol approval: preflight, fixed-port refusal, temporary process/evidence lifecycle, owned health, ordered cases, raw evidence, deterministic extraction/assessment/derivation, periodic Windows `GetProcessMemoryInfo`, separate condition records, repeatability, byte-exact promotion, and final schema/reference validation.
- Actual real-pilot observations delegate to the frozen identity builder; `CEC-FOUNDATION-016@2` produces the exact condition/revision/attempt-aware observation and artifact identity.
- Experiment mapping records every valid candidate response as a `MEASURED` candidate assertion, even when the exact candidate text is `ABSENT`, `UNKNOWN`, `AMBIGUOUS`, `NOT_DETERMINABLE_FROM_RECORD`, or `ABSTENTION`. Candidate strings do not become Foundry epistemic verdicts.
- Deterministic mappings exist for `COMPLETED_OUTPUT`, `FAILED_STARTUP`, `FAILED_TRANSPORT`, `FAILED_TIMEOUT`, `FAILED_HTTP`, `FAILED_EXTRACTION`, and `FAILED_TRUNCATION`; a completed procedure may contain failed cases without implying capability success.
- The full production path passed a no-model 72-history dress rehearsal: two schema-valid linked records, 36 histories per condition, 72 unique condition/revision/attempt-aware observations, derivations, measurements, injected failure states, repeatability blocks, exact promoted evidence, and fresh-root reference resolution.
- Startup/preflight witnesses prove changed identity, occupied port, and wrong/dead ownership abort without fabricated case observations. Process-memory probe failures remain explicit missing measurements; peak process-attributable VRAM remains `NOT_DETERMINABLE_FROM_RECORD`.
- Resource measurement is frozen before results: startup/load, per-case and total durations; Windows process PeakWorkingSetSize and PrivateUsage sampling; exact llama.cpp timing/allocation evidence; and explicit `NOT_DETERMINABLE_FROM_RECORD` for peak process-attributable VRAM unless a later reviewed reliable surface exists.
- No dependency was added for the protocol. Standard-library subprocess/HTTP/hash/timing/filesystem support and the existing `jsonschema` dependency are sufficient.
- Before any server start, v1.4 verifies the externally approved protocol SHA-256, exact ordered 18-case references, every raw case-file SHA-256, and a corpus aggregate. Altered identity, added/removed files, reordered frozen material, or same-ID content mutation fails closed.
- Execution source identity binds exact SHA-256 values for the production executor, harness, real-model adapter/protocol machinery, entry point, every schema loaded by the catalog, and the accepted capability/runtime provenance records. The verified aggregate and observed Git HEAD/control state are retained as experiment evidence; Git cleanliness is an integrity control, not an epistemic fact.
- Generated run IDs are validated safe single components and create-only. Durable records use `records/{experiment_id}/revision-{revision}/`; existing generated or durable roots are refused, promotion is create-only, and a deliberate rerun requires a new run ID and experiment revision.
- A begun but incomplete condition becomes a durable schema-valid `FAILED` experiment containing only actual case histories and evidence. It records distinct startup, readiness/ownership, unexpected server termination, shutdown, executor, finalization, and promotion failure causes, omits repeatability, and never creates placeholder histories.
- A completed linked condition remains independently durable when the later condition fails. No earlier failed or completed revision can be overwritten.
- Pilot hardware records retain the verified RX 7600 mapping and use explicit `NOT_DETERMINABLE_FROM_RECORD` structures for CPU identity, RAM capacity, VRAM capacity, and peak process-attributable VRAM when the reviewed run surfaces do not establish them.
- The v1.4 execution-source aggregate is `904edc6b93435a62ac3589c9d6b32ab052c78c8004676a2408646ed1b2f86b6f` across 14 frozen files. The package version surface is now explicitly included in that identity.
- Forcing witnesses prove the exact approved digest permits the full no-model rehearsal, a one-character mismatch reaches no corpus/source/model preflight or server, a structurally legal treatment mutation with a rewritten companion digest is still rejected against the unchanged external approval, mismatch creates no generated/durable/case history, and the production CLI cannot omit the approval argument.
- `TOTAL_PROCEDURE_NS` now describes elapsed monotonic time through completion or failure after lifecycle cleanup actually attempted; it no longer implies both attempts occurred for an early failed procedure.
- The first authorized real-model execution ran exactly once from reviewed Git baseline `a8df14cac8b63d78576b4a083cc2f9608faf310f` with run ID `QWEN3-4B-PILOT-20260808-R1`, experiment revision `1`, and approved protocol SHA-256 `279b1f20d6b805d262dce1db68105f051c919d506782ade2d4bded2ede2e182d`. No retry or post-result tuning occurred.
- Primary experiment `EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@1` is durably `COMPLETED`: 36 measured case histories, 36 schema-valid generative `PREDICTED` derivations, 183 measurements, no failures or abstentions, and two condition-local attempts with `identical_observations: true`. All 36 deterministic expectation comparisons recorded mismatch; that measurement grants no standing.
- Linked experiment `EXP-QWEN3-4B-FOUNDATION-TEMPZERO-001@1` is durably `FAILED`. Its first case invocation wrote a failed raw observation reporting a missing candidate-message evidence path; the procedure then recorded `FAILED_EXECUTOR` / `PilotProtocolError: failed real-model observation lacks durable evidence`, preserved zero completed case histories, two procedure measurements, the abort and server lifecycle evidence, and no derivation or repeatability claim. The CLI exited `1`; the completed primary record remained intact. No second temperature-zero attempt was invoked.
- The real-run records retain the approved protocol digest, corpus aggregate `cf2dff8a7954427d2fc5f7851a61f4e56ea3b0bc7f9332fd2d8d70004c8bb348`, execution-source aggregate `904edc6b93435a62ac3589c9d6b32ab052c78c8004676a2408646ed1b2f86b6f`, exact runtime/model references, timestamps, latency and Windows process-memory observations, and explicit unavailable peak process-attributable VRAM.
- Post-run local validation found both experiment records schema-valid, all 36 primary derivation records schema-valid, all cited durable evidence resolvable, and the promoted trees byte-identical to their generated sources: 270 primary files and 13 temperature-zero files with no missing, extra, or hash-mismatched files.
- Independent post-run review accepts both revision-1 records as immutable experiment history. Primary `EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@1` is accepted completed evidence, including the governed v1.4 0/36 deterministic expectation measurement. Temperature-zero `EXP-QWEN3-4B-FOUNDATION-TEMPZERO-001@1` is accepted as a genuine `FAILED` Foundry procedure record, not candidate-performance evidence.
- A deterministic no-inference witness confirms the temperature-zero failure was caused by the supported Windows path budget: the exact old primary candidate-message path is 245 characters and writes successfully, while the corresponding old temperature-zero path is 266 characters and reproduces `FileNotFoundError`. The current environment succeeds through 259 absolute-path characters and fails beginning at 260.
- Frozen protocol `PILOT-QWEN3-4B-FOUNDATION-V1.5` version `1.5.0`, SHA-256 `5971ec9a3eca436316d11cccf18e699763748e0dbbc8b08cd146ba7b6bdb73fc`, binds implementation `0.6.0` and execution-source aggregate `d4be9428807271533bb9f3e3702007248d129c5067c4f9475643fd62832e191f` to the path-budget correction only.
- The v1.5 guard runs after external protocol approval and before generated-root creation, corpus/source/model preflight, port handling, server startup, transport, or case invocation. It mechanically enumerates 1,088 generated and durable paths across both conditions, both attempts, and all frozen cases; enforces the measured 259-character absolute-path and 255-character component budgets; and rejects without experiment history. Under the reviewed checkout/output roots, the old 26-character run ID is unsafe and the mechanically calculated maximum safe run-ID length is 19 characters.
- The v1.5 correction does not change the model, runtime, corpus, prompt, candidate-visible interface, reasoning controls, uncertainty taxonomy, sampling, seed, context, output cap, retry policy, assessors, derivation, promotion, or `FAILED` lifecycle.
- Independent review accepted baseline `514eed407cd43569aa587d2ad9948f71c31f5ba9`, protocol v1.5 SHA-256 `5971ec9a3eca436316d11cccf18e699763748e0dbbc8b08cd146ba7b6bdb73fc`, implementation `0.6.0`, harness `0.3.0`, and execution-source aggregate `d4be9428807271533bb9f3e3702007248d129c5067c4f9475643fd62832e191f`, then authorized one revision-2 execution with run ID `QWEN-P5-R2`.
- The single authorized production command exited `0`. Both `EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@2` and `EXP-QWEN3-4B-FOUNDATION-TEMPZERO-001@2` are durably `COMPLETED`, each with 36 measured histories, 36 schema-valid derivations, 183 measurements, no failures or abstentions, and condition-local `identical_observations: true`. Each condition records 0/36 deterministic expectation matches; these measurements grant no standing.
- The v1.5 path guard approved 1,088 planned paths; the longest planned path was the 250-character generated temperature-zero candidate-message path, below the frozen 259-character limit. The final generated and durable trees contain 270 byte-identical files per condition, all references resolve, and no actual file escaped the guarded topology.
- Four temporary server lifecycles occurred, one per condition attempt. All four record owned readiness, child exit code `1` after governed shutdown, and `forced_kill: false`; no `llama-server` remains running. No retry, tuning, protocol change, result rewrite, dossier work, or Phase 6 advancement occurred.
- Independent post-run inspection identified systematic strict-comparison contamination from one exact empty Qwen wrapper form, `<think>\n\n</think>\n\n`, in every completed real Qwen observation. The revision-1/revision-2 0/36 measurements remain immutable evidence of exact interface nonconformance under their frozen execution profiles; they are not sufficient by themselves as measurements of substantive answer correctness.
- The deterministic forensic census covers exactly 108 completed observations: revision-1 primary, revision-2 primary, and revision-2 temperature-zero, 36 each. All 108 carry the same byte-distinct wrapper. Applying only exact-wrapper decomposition and then the unchanged frozen assessor yields a post-hoc diagnostic 16/36 match count in each source condition: 48 `WRAPPER_ONLY_MISMATCH` and 60 `SUBSTANTIVE_MISMATCH` overall, with no unrecognized or unassessable output. This derived diagnostic does not rescore or supersede experiment history and grants no standing.
- No-model instrument controls traverse a llama-server-shaped response envelope, the actual `extract_candidate_completion`, `RawObservation`, and the actual `PilotDeterministicAssessor`: NULL is 0/18, ORACLE is 18/18, WRONG is 0/18, and WRAPPED_ORACLE is strict 0/18 while exact-wrapper diagnostic reassessment is 18/18. Deliberately broken floor, ceiling, wrong-answer, wrapper, and pipeline-path controls all fire.
- A tracked fairness witness records exact string, information-state token, JSON object, JSON array, and numeric JSON surfaces across exact, wrapped, whitespace, reordered, fenced, prose, malformed, and wrong variants while retaining `UNRULED` where substantive equivalence has not been decided.
- The accepted first metamorphic foundation at `dd8ec217…` implemented only `EXPECTED_OUTCOME_UNCHANGED` through three active variants, plus one canonicalization-erased proposal. Its v1 manifest remains historical calibration evidence and is extended, not rewritten, by the v2 surface described below.
- The calibration surface includes a deterministic 18-case reviewer audit packet without builder validity verdicts. Ruling 70 remains controlling: durable model response text is verbatim, the diagnostic remainder is a different derived assertion, and no production parser/normalizer or AUREA ingress transformation is authorized.
- Future dossiers must distinguish capability identity from execution-profile-specific measurements, including model artifact, runtime/build, chat template, interface, reasoning mode, sampling, seed, context, output cap, and decoding/scaffolding condition. The current capability/dossier schemas remain unchanged.
- Independent review accepted the calibration foundation at `dd8ec217c490353045dde7bb9a24c99422292eaf` as valid current calibration evidence. Its exact-wrapper result remains diagnostic only and neither supersedes experiment history nor establishes standing.
- `calibration-source-manifest.v1.json` makes calibration derivation fail closed against the accepted source baseline, exact v1.5 protocol, ordered 18-case corpus, three completed experiment-record hashes, and all 108 ordered observation/assessment path-and-hash pairs before generated output is written.
- Independent corpus-validity review covers 18/18 exact current case revisions and hashes without changing seed bytes. Cases 011/012 are scoped to declared Foundry `ABSTENTION` taxonomy conformance; case 016 is scoped to its explicit `SOURCE_DERIVED` task instruction; the other cases are accepted as grounded/objective at their current revisions.
- Metamorphic specification v2 retains four active `EXPECTED_OUTCOME_UNCHANGED` variants, rejects one canonicalization-erased proposal, and adds five active `EXPECTED_OUTCOME_TRANSITION` variants. Variant, observation, artifact, generated-case, and prompt identities remain distinct from the unchanged base case ID.
- The `CEC-FOUNDATION-003@1` same-base forcing pair remains collision-free under reordered execution: the unlinked-policy variant stays `ABSENT`, while the explicit-due-date variant becomes `PRESENT("2026-02-11")`.
- No-model variant controls are ORACLE/NULL/WRONG 4/4, 0/4, 0/4 for active unchanged variants and 5/5, 0/5, 0/5 for active transitions. No model has been run against metamorphic material.
- The Phase 5 calibration-hardening pass at reviewed baseline `44d9f16ad130ed01a4f565c234f8e2c8a4122c84` has passed independent review. Its calibration source manifest, corpus-validity review, contrastive metamorphic v2 specification, controls, and historical experiment evidence remain unchanged by the following acquisition.
- Weak local anchor `CAP-QWEN3-0.6B-GGUF-Q8-0-001` acquires the publisher-controlled `Qwen3-0.6B-Q8_0.gguf` from immutable `Qwen/Qwen3-0.6B-GGUF` revision `23749fefcc72300e3a2ad315e1317431b06b590a` under ignored `vault/models/`.
- The selected Apache-2.0 artifact is exactly 639,446,688 bytes. Its local SHA-256 exactly matches upstream Git LFS SHA-256 `9465e63a22add5354d9bb4b99e90117043c7124007664907259bd16d043bb031`.
- The `WEAK_LOCAL_ANCHOR` designation is an experimental comparison role, not measured weakness, standing, admission, authority, trust, corroboration, or arbitration weight. Acquisition at reviewed baseline `e4d8f875b99135e676ddcc59a77a18fd4dfe3f5e` passed independent acquisition review.
- Pinned `llama.cpp` `b10330` version/device checks were repeated without a model path and still enumerate the RX 7600 as `Vulkan0`. Actual model/runtime compatibility remains `NOT_TESTED`.
- At the acquisition checkpoint no weak-anchor model load, model-backed server, inference, experiment, candidate output, seed-case execution, or metamorphic execution had occurred. That historical acquisition statement was superseded only by the separately authorized revision-1 execution recorded below; Phase 5 remains open.
- The weak-anchor design now freezes one prospective non-thinking execution profile for all 18 seed cases plus nine reviewed active metamorphic variants, with two attempts and no inherited temperature-zero condition. Capability identity remains distinct from execution-profile identity.
- A deterministic no-model rehearsal exercised the real serialization, extraction, observation, assessor, derivation, identity, reference, failure, and Windows path-budget surfaces: 54/54 ORACLE control histories matched. Exact local payload hashes and non-inference runtime probes passed; model/runtime compatibility remains `NOT_TESTED`.
- The frozen protocol and rehearsal are calibration/design artifacts only. They grant no standing and do not authorize model loading, server startup, inference, experiment history, dossier work, or Phase 6.
- Corrective review of protocol v1.0 at `e1870efd8f1b5bd7c7174d975944472169596461` retained its accepted one-condition treatment but found it was not execution-ready: no production executor or complete same-path production dress rehearsal existed. Protocol v1.0 remains immutable historical evidence.
- Production protocol v1.1 at `33c6e8e042af8453dd0f729a392955833334eb9b` established the accepted production-engine foundation, but independent review found two consistency blockers: stale deferred/future architecture bindings and a false inherited linked-condition limitation in prospective one-condition records. Protocol v1.1 remains immutable reviewed-with-blocker evidence.
- Corrected protocol `PILOT-QWEN3-0.6B-WEAK-ANCHOR-V1.2` mechanically binds `src/run_weak_anchor_pilot.py`, `src/aurea_foundry/weak_anchor_executor.py`, and `WeakAnchorProductionEngine`; completed and failed prospective records now state one-condition truth and contain no fabricated linked relationship.
- The actual production executor passed a new injected-boundary v1.2 no-model dress rehearsal with 54 histories, schema-valid derivations/experiment record, byte-exact promotion, 904 planned generated/durable paths, and the complete deliberate failure slate. Independent review subsequently accepted v1.2 for the single execution recorded below.
- Independent review authorized exactly one weak-anchor revision-1 execution from baseline `db8a27cfbe3ae874c2c67431068da5938f3b06d8` under protocol `PILOT-QWEN3-0.6B-WEAK-ANCHOR-V1.2`, approved SHA-256 `58fe3eaf3ed4782979a2f9278121f9200513bdeea5c0b822459bddca86c37d61`, and run ID `WEAK-P5-R1`.
- The authorized production command ran once, exited `0`, and created durable `EXP-QWEN3-0.6B-WEAK-ANCHOR-PRIMARY-001@1` history with status `COMPLETED`: 54 measured histories, 54 schema-valid derivations, 273 measurements, no failures or abstentions, and two ordered attempts with `identical_observations: true`. No retry or post-result tuning occurred.
- The frozen deterministic assessor recorded 0/54 expectation matches. This is an experiment measurement only; it grants no standing and was not normalized, rescored, or reinterpreted during this execution pass.
- Post-run validation resolved all 111 unique cited durable references and proved exact generated-to-promoted identity across 450 files. Peak server `PeakWorkingSetSize` ranged from 764,796,928 to 893,992,960 bytes; peak server `PrivateUsage` ranged from 1,323,720,704 to 1,437,765,632 bytes. All 54 peak process-attributable Vulkan VRAM measurements remain explicitly `NOT_DETERMINABLE_FROM_RECORD`.
- The exact acquired Qwen3-0.6B artifact and pinned llama.cpp execution profile loaded and completed both attempts on the observed RX 7600 environment. This establishes operational compatibility only for that frozen execution profile, not generalized capability or standing.
- No candidate output entered AUREA Core or Ruling-70 ingress. No dossier, constrained-decoding pass, semantic-normalization rule, integration proposal, revision 2, or Phase 6 work was created. Independent post-run review accepted the immutable revision-1 history as experiment evidence without standing.
- The provenance-bound weak-anchor calibration extension pins accepted source commit `93299fe85974b2f68153de8c14f3d484b8eb49a0`, protocol v1.2, the exact experiment record, all 54 ordered observations/assessments/derivations, 18 seed cases, nine active metamorphic identities, and the reused accepted Phase-5 calibration artifacts. The commit is an integrity/provenance source, not epistemic authority.
- The strict weak-anchor history remains exactly 0/54 matches, two attempts, `identical_observations: true`, zero execution failures, and zero abstention records. The exact recognized `<think>\n\n</think>\n\n` wrapper is present in 54/54 observations. Exact-wrapper-only diagnostic reassessment classifies 4 observations as `WRAPPER_ONLY_MISMATCH` and 50 as `SUBSTANTIVE_MISMATCH`; each attempt contributes 2 and 25 respectively.
- Seed cases account for all four diagnostic matches (4/36). The four active `EXPECTED_OUTCOME_UNCHANGED` variants record 0/8 strict and 0/8 diagnostic matches across attempts; the five `EXPECTED_OUTCOME_TRANSITION` variants record 0/10 strict and 0/10 diagnostic matches. A changed answer counts only when it satisfies the frozen derived expectation.
- The deterministic 0.6B/4B contrast preserves Q8_0 versus Q4_K_M as a confound and reports only measured surfaces. It creates no global score, trust claim, architectural ranking, or standing. At that Phase-5 checkpoint no rerun or weak-anchor revision 2 was authorized and Phase 6 remained gated.
- Independent review accepted the underlying post-run calibration findings and required a derived-report representation correction only. V1 diagnostic/contrast/control bytes remain historical evidence; corrected v2 reports remove the false `deterministic expectation match:MEASURED` missing-resource entry and preserve actual Vulkan VRAM unavailability.
- The corrected contrast is seed-only and execution-profile-aware: weak primary revision 1 is 36 seed observations with 0 strict, 4 exact-wrapper diagnostic, and 32 substantive mismatches; 4B primary revisions 1 and 2 and temperature-zero revision 2 remain three separately identified 36-observation profiles, each with 0 strict, 16 diagnostic, and 20 substantive mismatches. Weak metamorphic observations remain a separate weak-only surface.
- The complete deterministic package generator now reproduces the preserved v1 source manifest and sidecar plus the corrected v2 diagnostic, contrast, controls, and sidecars. Source-manifest SHA-256 remains `62d1a83c60e6c25e6f4f693ddc49b0faecb209599dd2d97ffc34a3782bc994d4`; its accepted source population did not change.

## Independent schema re-review result

Commit `dc3b35bb127e655ecb917d8f567fff621dae7911` was inspected directly rather than accepted from the builder report.

The PLANNED lifecycle correction is structurally coherent:

- `started_at` and `completed_at` must use the explicit missing-state structure;
- `measurements`, `case_results`, `failures`, and `abstentions` must be empty;
- `derivation_chain_refs` and `repeatability` remain forbidden;
- forcing tests cover concrete timestamps and each nonempty result collection using the real Draft 2020-12 validator.

`FAILED` is now specialized only as required for a begun Phase 5 pilot procedure: concrete timestamps, at least one preserved failure, honest missing derivation where no candidate derivation exists, and no repeatability. General `RUNNING` and `ABSTAINED` top-level lifecycle semantics remain deliberately unresolved.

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

## Historical independent Phase 5 pre-run review result (superseded)

The following review result applies to historical protocol v1.0.0 at commit
`14527f29cd9b42d3e04f081cc12827f4b34baa9b`. Its six corrective findings are
resolved by the frozen v1.2.0 protocol and production implementation described
in the current `Completed` and `Next phase` sections; the historical text is
retained as review provenance rather than current repository state.

Commit `14527f29cd9b42d3e04f081cc12827f4b34baa9b` was inspected directly rather than accepted from the builder report. The diff is one coherent protocol-freeze commit over the expected eight files, with no inference result, model/runtime payload, dependency change, Core access, dossier, or AUREA integration.

The following frozen choices are accepted and are **not** reopened by this review: the accepted Qwen/runtime identities; all 18 SLM-applicable cases and deterministic order; the evaluator-neutral candidate-visible interface; the primary non-thinking sampling (`seed=424242`, `temperature=0.7`, `top_p=0.8`, `top_k=20`, `min_p=0`, `presence_penalty=1.5`); the separate temperature-zero condition; 4,096 context; 256 output-token cap; zero retries; deterministic assessment; no post-result tuning; loopback-only temporary-server architecture; and generative `PREDICTED` standing on valid model output.

The exact llama.cpp `b10330` documentation independently supports the frozen server flags and request fields, including reasoning-off controls, prompt-cache disabling, sequential/single-slot operation, and per-response timings. The model-facing isolation and deterministic assessor coverage are mechanically tested before results.

The protocol is **not yet approved for inference** because four experiment-history semantics remain underdefined or inconsistent:

1. **Repeatability and experiment-record topology are not frozen.** Two conditions × two attempts are specified, but the protocol does not define how the schema's single repeatability block maps to the two analytical conditions or exactly what constitutes an identical observation. This must be decided before results, not afterward.
2. **Condition identity is absent from observation/derivation IDs.** Current real-model derivation IDs and the generic harness observation IDs use case + attempt only, so primary and temperature-zero attempts can collide or become ambiguous.
3. **Failure/timeout derivation is not honest under the promised five-stage path.** A timeout or transport failure writes raw evidence and raises before `last_outcome` exists; generic harness handling then emits a different three-stage chain. The corrected protocol must represent only stages actually completed and must not fabricate a `PREDICTED` model output when no valid completion exists.
4. **Completion truncation is not frozen.** `extract_candidate_text` currently ignores `finish_reason`, so a response ending because of the 256-token limit could be scored as though it were a completed answer. The protocol must distinguish accepted completion from truncation before results.

Two additional fail-closed execution guards are required in the same correction:

5. Refuse startup if fixed loopback port `18080` is already occupied, and ensure later health traffic belongs to the process started by the experiment rather than a pre-existing listener. Do not silently choose another port.
6. Re-run the accepted runtime's non-inference device enumeration immediately before server start and require `Vulkan0` to resolve to the AMD Radeon RX 7600. Record the exact enumeration output; dynamic free-memory values are observations, not identity constants.

Also correct evidence terminology so it claims exact HTTP **request-body/response-body** bytes rather than full HTTP framing/headers, because the current standard-library transport preserves bodies and status metadata, not the complete wire representation.

The corrective pass must create a new reviewed protocol identity/version/hash before inference. No Qwen model load or corpus execution is authorized by this review.

## Independent Phase 5 production-engine review result

Reviewed baseline `a610dd57e74e82f9f4efeaea045d7e534e2b8e81` accepted the existing treatment but withheld inference authorization. It established the experiment-history rule that a begun incomplete procedure becomes a durable `FAILED` record and identified four corrective boundaries: exact corpus/content freeze, immutable run and promotion roots, reviewed source-byte identity, and honest measured-or-missing hardware provenance. Protocol v1.3.0 and pilot implementation v0.4.0 implement those corrections without changing the accepted treatment. Independent inspection of the resulting commit is still required before inference.

Reviewed baseline `bd10dfead2474c6a2263c2b427b07183dc142ed6` accepted those corrective findings and identified one final blocker: the loaded protocol identity was internally self-consistent but not externally anchored to the independently reviewed identity. Protocol v1.4.0 and pilot implementation v0.5.0 add that required execution-time anchor without changing the accepted Qwen treatment. Independent inspection of the resulting commit and provision of its exact approved digest remain required before inference.

## Independent Phase 5 revision-1 post-run review result

The reviewed v1.4 digest was supplied for the single authorized revision-1 execution described above. Independent post-run review accepts the primary `COMPLETED` record and linked temperature-zero `FAILED` procedure record as immutable experiment history. It confirms the leading defect as the generated-path budget failure and authorizes only the v1.5 instrument correction. It does not authorize a rerun, revision 2, tuning, dossier work, or Phase 6.

## Independent Phase 5 v1.5 review and authorized revision-2 execution

Independent review accepted the exact v1.5 protocol/source identity and separately authorized one immutable revision-2 execution from baseline `514eed407cd43569aa587d2ad9948f71c31f5ba9`. The production run used only run ID `QWEN-P5-R2`, revision `2`, and the approved v1.5 digest. Both linked conditions completed with 36 actual histories apiece. Revision 1 remains unchanged, and revision 2 awaits independent post-run review as experiment history rather than standing.

## Not completed

- Semantic normalization, wrapper acceptance, general substantive-equivalence rules, and production parsing remain unruled.
- The exact 18-case corpus-validity review is complete at current revisions; future case changes or additions make that review stale and require a new review.
- The Phase-7 Option-C representation foundation is independently accepted, but no production comparison question or exact source population has been selected and no real comparison package or generated view exists. Weak-anchor treatment, generated-view implementation, any post-v1 aggregate proposal, next-capability selection/acquisition/execution, Phase 8, Phase 9, AUREA-directed model/tool egress, and the Shadow Harness remain unresolved and unauthorized.
- No AUREA integration exists.
- No external AUREA evaluation case has been authored.

## Phase 5 closeout

Independent review accepts the weak-anchor calibration representation correction at `e4d3e635b0e2efd6d106369637f21cf5c0163118`. Weak acquisition review, protocol v1.2 review, weak revision-1 execution review, post-run calibration review, and the v2 representation-correction review are complete. The Phase-5 calibration stopping criterion is satisfied.

The accepted calibration facts remain governed weak-anchor strict history 0/54; recognized exact wrapper 54/54; 4 exact-wrapper-only mismatches; 50 substantive mismatches; weak seed surface 36 observations with 0 strict, 4 diagnostic, and 32 substantive; unchanged metamorphic surface 0/8 strict and diagnostic; transition metamorphic surface 0/10 strict and diagnostic; and each Qwen3-4B primary revision 1, primary revision 2, and temperature-zero revision 2 surface at 36 observations, 0 strict, 16 diagnostic, and 20 substantive. Q8_0 versus Q4_K_M remains an explicit confound. These facts create no score, ranking, trust, authority, or standing.

Constrained decoding is not required to calibrate the current instrument. Any future constrained-decoding experiment would be a separately designed execution profile answering a new capability question and would require its own reviewed protocol and authorization. No further weak-anchor or 4B execution is authorized by this closeout.

## Next phase

The next justified gate is an architect/reviewer decision selecting the first production comparative question and its exact source population. That decision is required before construction of any real comparison record or generated view.

If the proposed population includes the weak anchor, its evidence role must be resolved first as one of: calibration-context only; an independently accepted dossier-backed peer; or an explicitly labeled evidence-level contextual contrast that is not called dossier-to-dossier. Implementation convenience must not choose among those options. The generated-view implementation, any post-v1 aggregate proposal, next-capability selection/acquisition/execution, Phase 8, Phase 9, AUREA-directed model/tool egress, and the Shadow Harness remain separately unresolved and unauthorized.

See `FOUNDRY_BUILD_PATH.md` for the longer gated sequence beyond the next phase.
