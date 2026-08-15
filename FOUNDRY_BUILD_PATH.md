# AUREA Foundry Build Path

## Purpose

This file is the durable operational roadmap for AUREA Foundry.

It answers two questions:

1. **Where are we now?**
2. **What sequence of work gets Foundry from an empty evaluation shell to ruled evidence about real capabilities?**

This is a build path, not an AUREA ruling. It does not admit a capability, grant standing, or authorize Core changes. `FOUNDRY_BUILD_CONTRACT.md`, the current ruled AUREA record, and explicit architect decisions outrank this roadmap if they conflict.

The roadmap should change only when repository reality, measured evidence, or a governing decision justifies the change. Do not silently reorder it for implementation convenience.

## Status legend

- **COMPLETE** — built and independently reviewed at the current scope.
- **NEXT** — next justified Foundry pass.
- **PLANNED** — expected work, but task-specific design decisions remain open until that phase.
- **GATED** — cannot proceed merely because implementation is convenient; requires evidence, a ruling, or explicit authorization.
- **ONGOING** — repeated whenever a new capability/version is evaluated.

## Fixed lifecycle

Every candidate capability follows this evidence path:

`acquire → exercise → evaluate → dossier → future ruling`

Operationally:

`Vault → Work → Foundry evaluation → capability dossier → ruling`

No phase may silently convert measurement into standing.

---

# Phase 0 — Repository, governance, and boundary foundation

**Status: COMPLETE**

Built:

- private Foundry repository and stable `main` branch;
- Foundry/Core separation contract;
- structural Core-boundary guard with fires-controls;
- role-based `REVIEWER.md` and `BUILDER.md` workflow;
- mandatory builder → independent repository review loop;
- repository/artifact provenance policy;
- durable dependency contract and pinned development dependency surface;
- hardware/operational baseline.

### Exit condition

A fresh agent can reconstruct the operating rules from the repository, and prohibited direct Core access is mechanically checked rather than merely discouraged.

---

# Phase 1 — Schema foundation

**Status: COMPLETE**

Built and independently reviewed:

- capability manifest schema;
- experiment record schema;
- derivation-chain schema;
- capability dossier schema;
- candidate capability-evaluation case schema;
- Ruling-77-compatible external AUREA evaluation-case schema;
- real JSON Schema Draft 2020-12 validation;
- structural false standing/export flags;
- explicit ABSENT / UNKNOWN / AMBIGUOUS / NOT_DETERMINABLE states;
- pre-acquisition artifact honesty;
- PLANNED experiment honesty;
- derivation inheritance fires-controls.

### Deliberately unresolved

`FAILED` is specialized only for the begun Phase 5 pilot procedure that now requires it. General `RUNNING` and `ABSTAINED` experiment lifecycle semantics remain open until a future experiment needs those distinctions.

### Exit condition

Foundry can represent candidate identity, evaluation cases, experiment history, derivation, and dossiers without fabricating missing values or granting authority.

---

# Phase 2 — Capability-evaluation corpus foundation

**Status: COMPLETE**

The first versioned corpus evaluates **candidate capabilities**, not AUREA herself.

Built and independently reviewed:

- `aurea-foundry-candidate-capability-evaluation` v1.0.0;
- 18 individually inspectable Foundry-authored cases across nine categories;
- explicit `PRESENT`, `ABSENT`, `UNKNOWN`, `AMBIGUOUS`, `NOT_DETERMINABLE_FROM_RECORD`, and `ABSTENTION` outcomes;
- adversarial fabrication traps and answerable controls;
- instruction/schema adherence cases with objective checks;
- provenance/derivation fidelity cases;
- deterministic derivation case revision 2 preserving upstream epistemic status;
- corpus provenance/research notes and revision policy;
- real Draft 2020-12 validation plus semantic fires-controls;
- structural separation from Ruling-77 AUREA evaluation cases;
- no aggregate authority-bearing score.

### Exit condition

A versioned initial corpus exists, validates cleanly, contains forcing controls for missing-information/fabrication behavior, preserves derivation standing, and can be consumed without selecting a real model yet.

**Exit condition satisfied.**

---

# Phase 3 — Evaluation harness and experiment infrastructure

**Status: COMPLETE**

Built and independently reviewed at the current scope:

- narrow capability adapter protocol independent of AUREA Core;
- trusted deterministic/inherited and generative/predicted derivation policies;
- structural candidate-visible projection containing only case reference, input, and context;
- closed synthetic fixture orchestration outside the candidate-visible request;
- exact raw-observation persistence before deterministic assessment;
- explicit output, abstention, and adapter-failure paths;
- attempt-specific governed derivation chains preserving epistemic status;
- governed synthetic capability manifest with verified local artifact hash;
- governed completed experiment record from two measured attempts;
- ignored generated-output surface and deliberately promoted durable proof records, including every exact cited raw observation;
- semantic fires-controls against consistent multi-step deterministic standing upgrades and nested evaluator-metadata leakage;
- runtime Draft 2020-12 validation with the pinned `jsonschema` package;
- standard-library timing and environment reporting with honest missing resource states;
- no model, learned judge, real candidate runtime, or Core integration.

The accepted harness supports the two adapter classifications required to proceed: deterministic adapters may inherit source standing, while generative adapters are recorded as `GENERATIVE` with `PREDICTED` output standing. Candidate output cannot assign or override this classification.

Normal generated outputs remain ignored. The promoted synthetic proof retains every raw observation cited by its completed experiment record. General filesystem semantics for opaque artifact references remain phase-owned and may be narrowed during real experiment promotion if needed.

### Gate

The harness must pass its own fires-controls with a synthetic or deterministic fixture before a real candidate model is treated as an experiment source.

**Gate satisfied.**

### Exit condition

A known fixture can travel through `case → capability adapter → observation → derivation → experiment record` reproducibly with no Core access and no fabricated metadata.

**Exit condition satisfied.**

---

# Phase 4 — First real capability acquisition

**Status: COMPLETE**

The first real candidate was selected and acquired for the current Windows hardware under a specific later evaluation question.

The first generative candidate remains bounded by the current machine:

- Ryzen 5 7600;
- Radeon RX 7600, 8 GB VRAM;
- 16 GB RAM;
- one generative model loaded at a time;
- approximately 4K initial context;
- no fine-tuning unless a later experiment establishes a reason.

Built and independently reviewed:

- selected publisher-controlled `Qwen/Qwen3-4B-GGUF` at immutable revision `bc640142c66e1fdd12af0bd68f40445458f3869b`;
- selected exact `Qwen3-4B-Q4_K_M.gguf` artifact;
- acquired the 2,497,280,256-byte model under ignored `vault/models/` and recorded SHA-256 `7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5`;
- independently verified that digest and exact byte size against the immutable upstream LFS pointer;
- recorded Apache-2.0 from the exact publisher revision;
- selected and acquired `llama.cpp` release `b10330`, target commit `687e7789271ec1276e3470f158428e11a4f80b6f`, Windows x64 Vulkan package;
- independently verified the runtime release asset as 34,146,638 bytes with SHA-256 `b4fcc9a055b8d4e3f2c0c14345c3eff0f5233a163e237979316835a4cc6d02f6` and MIT source license;
- retained model/runtime payloads outside Git while keeping durable capability, runtime, and selection/acquisition provenance in Git;
- recorded non-inference CLI/device checks without loading the model or running the corpus;
- preserved alternatives considered, inference-vs-observation labels, unresolved compatibility/behavior risks, and the rule that acquisition grants no standing.

The reviewer cannot re-hash ignored local-only files through GitHub. Local hash/size checks remain recorded observations. Any real experiment must re-run integrity preflight and refuse to execute if the acquired local artifact/runtime no longer match their durable identities.

### Exit condition

One candidate capability is acquired reproducibly and has a complete, honest manifest. Acquisition alone says nothing about capability quality.

**Exit condition satisfied.**

---

# Phase 5 — Pilot experiment

**Status: COMPLETE — CALIBRATION STOPPING CRITERION SATISFIED**

Run the first real capability against the applicable accepted corpus cases.

Before corpus execution, freeze the exact real-model adapter, prompt/interface serialization, model mode, runtime arguments, sampling parameters, output limits, and assessment contract. The frozen contract must remain candidate-visible only where intended and must not expose evaluator-only expectations or fabrication traps.

The acquired Qwen model supports thinking and non-thinking modes and its publisher documents mode-specific sampling guidance. The provisional acquisition-time `temperature = 0` note is not itself a ruled experiment configuration. Phase 5 must choose and freeze a publisher-informed primary condition before results are observed, record deviations explicitly, and measure repeatability separately rather than tuning after failures.

Measure at minimum where applicable:

- case success/failure;
- schema adherence;
- abstention behavior;
- ABSENT-field behavior;
- fabrication-trap failures;
- deterministic/fixed-seed and, where justified, temperature-zero repeatability;
- latency;
- RAM/VRAM use where measurement is practical and honest;
- model/runtime failures;
- generative `PREDICTED` derivation-chain preservation.

The experiment records what happened. It does not decide what AUREA should trust.

If real experiment promotion requires a canonical artifact-reference packaging convention beyond the accepted synthetic proof's local convention, define it here rather than retroactively inventing it in Phase 3.

Implemented and frozen before inference in protocol `PILOT-QWEN3-4B-FOUNDATION-V1.4` version `1.4.0` (earlier versions remain historical Git evidence):

- all 18 cases selected solely by structural SLM applicability, in deterministic case/revision order;
- one evaluator-neutral uncertainty taxonomy and closed candidate projection containing only fixed instructions, case reference, input, and context;
- publisher-informed non-thinking primary sampling with fixed seed and two attempts, recorded as its own future completed experiment;
- analytically separate temperature-zero repeatability with only temperature changed and two attempts, recorded as a second linked future completed experiment;
- temporary loopback-only, single-slot `llama-server` per condition attempt with prompt caching disabled and no persistent service;
- exact runtime command, canonical request-body serialization, strict response-body/`finish_reason` extraction, timeouts, zero retries, and no post-result tuning;
- deterministic assessors for every selected case, with the prose-rationale limitation declared rather than replaced by a heuristic;
- fail-closed local model/runtime/archive/entrypoint integrity preflight;
- successful five-stage generative/`PREDICTED` derivation plus honest transport, extraction, and truncation failure-stage classifications;
- condition-aware IDs for every observation, derivation, measurement, failure, abstention, and evidence artifact;
- within-condition ordered repeatability signatures with exact extracted output text or stable failure state, and no cross-condition aggregate;
- fail-closed fixed-port/process ownership and non-inference `Vulkan0` / RX 7600 device mapping;
- startup, latency, total-duration, Windows process-memory, and honest unavailable-VRAM measurement plan;
- byte-exact raw-evidence capture and a record-relative, no-normalization promotion convention;
- exact raw-byte identities for all 18 cases plus exact sequence/set enforcement before server startup;
- exact execution-source identities for the executor, harness, adapter machinery, entry point, schemas, and acquisition records, with Git state retained only as an integrity control;
- safe create-only generated run roots and revisioned create-only durable roots that cannot overwrite existing history;
- durable schema-valid `FAILED` condition records containing only actual histories/evidence, distinct procedure failure causes, and no repeatability claim;
- preservation of an already completed linked condition if the later condition fails;
- honest missing CPU, RAM, and VRAM identity/capacity fields except for the observed preflight RX 7600 mapping.
- a required externally supplied, independently reviewed protocol SHA-256 with no default, compared immediately after protocol load and before any experiment action.

Production implementation `0.5.0` is bound to harness `0.3.0` and provides the deliberate revision-aware `src/run_qwen_pilot.py` entry point. A complete fake-process/fake-HTTP rehearsal exercises the same orchestration path without loading the model: two linked non-aggregated condition records, 36 histories per record, all 72 condition/revision/attempt-aware observations, deterministic mappings, failures, repeatability, process-memory evidence, create-only promotion, and fresh-root reference validation. Corrective witnesses exercise the external protocol anchor, pre-start identity rejection, and durable partial-procedure failures.

Valid candidate output is recorded as a `MEASURED` candidate assertion with deterministic expectation match/mismatch separate. Candidate strings such as `ABSENT` and `UNKNOWN` do not become Foundry truth or epistemic verdicts. A procedure may be `COMPLETED` while retaining failed individual case histories; cases never invoked during an abort are never fabricated.

The local integrity preflight passed while freezing the protocol. This is not permission to reuse that approval later: the execution pass must run it again immediately before starting the temporary server.

The first authorized execution ran exactly once from reviewed Git baseline `a8df14cac8b63d78576b4a083cc2f9608faf310f` with run ID `QWEN3-4B-PILOT-20260808-R1`, experiment revision `1`, and approved v1.4 protocol SHA-256 `279b1f20d6b805d262dce1db68105f051c919d506782ade2d4bded2ede2e182d`. No retry or post-result tuning occurred.

The primary record `EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@1` completed with all 36 actual histories and condition-local repeatability. The linked temperature-zero record `EXP-QWEN3-4B-FOUNDATION-TEMPZERO-001@1` failed during its first case because the failed observation referenced a candidate-message evidence path that did not exist; it preserves `FAILED_EXECUTOR`, the underlying `PilotProtocolError`, zero completed case histories, its actual abort/server evidence, and no repeatability. The completed primary record remains independently durable. Both records and all primary derivations validate, cited durable references resolve, and promoted bytes match the generated trees exactly.

These records are experiment history, not a trust or admission decision. Independent post-run review accepts the primary revision-1 record as completed evidence and the temperature-zero revision-1 record as genuine `FAILED` Foundry procedure history rather than candidate-performance evidence. Both revision-1 trees are immutable. The governed primary result remains 0/36 deterministic expectation matches under the unchanged v1.4 interface.

The leading instrument defect is confirmed by a deterministic no-inference Windows witness. With the exact old output-root/run-ID/path geometry, the primary candidate-message path is 245 characters and succeeds; the temperature-zero equivalent is 266 characters and fails with `FileNotFoundError`. A direct boundary probe succeeds through 259 characters and fails at 260.

Protocol `PILOT-QWEN3-4B-FOUNDATION-V1.5` version `1.5.0`, SHA-256 `5971ec9a3eca436316d11cccf18e699763748e0dbbc8b08cd146ba7b6bdb73fc`, freezes implementation `0.6.0` and execution-source aggregate `d4be9428807271533bb9f3e3702007248d129c5067c4f9475643fd62832e191f`. The only experiment-semantic correction is a pre-execution path-budget guard. After external protocol approval and before root creation or any preflight/execution machinery, it enumerates 1,088 actual generated/durable paths covering preflight, all raw/case/server/abort evidence, derivations, assessments, and experiment records. It rejects any absolute path above 259 characters or component above 255 characters without creating experiment history. The old run geometry computes a maximum safe run-ID length of 19 characters, so the old 26-character run ID now fails closed.

The v1.5 correction leaves the model/runtime/corpus, prompt and candidate interface, reasoning controls, sampling, seed, context/output limits, retry policy, assessors, derivation semantics, promotion semantics, and `FAILED` lifecycle unchanged. Independent review accepted baseline `514eed407cd43569aa587d2ad9948f71c31f5ba9` and the exact v1.5 protocol/source identity, then separately authorized one revision-2 execution with run ID `QWEN-P5-R2`.

That single production execution exited `0`. Both linked revision-2 conditions are durably `COMPLETED` with 36 measured histories, 36 derivations, 183 measurements, no failures or abstentions, and `identical_observations: true` within each condition. Each records 0/36 deterministic expectation matches; the comparisons grant no standing. The path guard approved all 1,088 planned paths, with a 250-character longest path against the 259-character limit. Each generated tree and durable tree contains the same 270 files byte-for-byte, all references resolve, and revision 1 remains unchanged. No retry, post-result tuning, dossier work, or Phase 6 advancement occurred.

Independent post-run inspection then identified one exact empty Qwen wrapper form, `<think>\n\n</think>\n\n`, at the start of all 108 completed observations across revision-1 primary and both completed revision-2 conditions. The original strict 0/36 figures remain immutable experiment history and evidence of output-contract nonconformance. They are not silently replaced with a corrected score and are not sufficient alone to measure substantive-answer correctness.

Independent review accepted the Phase-5 calibration foundation as valid current calibration evidence. It provides a provenance-bound deterministic census, real-pipeline NULL/ORACLE/WRONG/WRAPPED_ORACLE controls, deliberate fires-controls, a strict-versus-diagnostic fairness surface, the first explicit `EXPECTED_OUTCOME_UNCHANGED` metamorphic specification, deterministic variant generation, candidate-visible effectiveness rejection, and an 18-case reviewer audit packet. The census diagnostic is 16/36 after exact-wrapper decomposition for each of the three completed source conditions, totaling 48 wrapper-only and 60 substantive mismatches; it remains a post-hoc derived diagnostic with no standing.

Calibration derivation now fails closed against a tracked source manifest that pins the accepted baseline, protocol, ordered 18-case corpus, three completed experiment records, and the ordered 108 observation/assessment population at byte level. The independent corpus-validity disposition covers 18/18 exact current case hashes, with cases 011/012 scoped to declared Foundry `ABSTENTION` taxonomy conformance and case 016 scoped to its explicit `SOURCE_DERIVED` task instruction.

Four declared semantics-preserving transformations are candidate-visible and one proposed JSON key-order change is rejected because canonical candidate serialization erases it. Five separate `EXPECTED_OUTCOME_TRANSITION` variants mechanically convert absent, unknown, ambiguous, or underdetermined bases to answerable derived cases. Same-base variants retain distinct derived execution identities without changing seed case IDs. Active unchanged controls are ORACLE 4/4, NULL 0/4, and WRONG 0/4; transition controls are ORACLE 5/5, NULL 0/5, and WRONG 0/5. Generated variants remain temporary/ignored and do not create a second seed corpus. At this calibration-foundation checkpoint no model had run against them; the later accepted weak-anchor revision-1 execution did run all nine active variants as recorded below. Ruling 70's verbatim model-ingress rule remains unchanged: no production wrapper stripping, parser, normalization, candidate rerun, or AUREA transformation is built.

Future dossiers must distinguish capability identity from execution-profile-specific measurements. The later design must preserve, where applicable, model artifact, runtime/build, chat template, fixed interface, reasoning mode, sampling, seed, context, output cap, and decoding/scaffolding condition. At that calibration-foundation checkpoint this was a carried design requirement only; capability/dossier schemas and Phase 6 remained unchanged and gated.

### Exit condition

The run is reproducible from recorded artifacts/runtime/arguments, failures are preserved rather than smoothed, raw evidence is retained for promoted results, and the experiment record validates without inventing missing measurements.

---

# Phase 6 — First capability dossier

**Status: COMPLETE / FIRST DURABLE DOSSIER INDEPENDENTLY ACCEPTED**

Convert the pilot's experiment history into the first durable capability dossier.

Accepted real Phase-5 history exposed three representability defects in historical capability-dossier schema v1: a pre-derivation procedure failure could not record unavailable derivation provenance without a placeholder; dossier-wide repeatability could collapse distinct condition/revision histories; and numeric-only resource entries could not preserve explicit unavailable Vulkan VRAM. Versioned schema v2 corrects only those evidence-representation defects while preserving v1 byte-for-byte. At that prerequisite checkpoint first dossier creation remained blocked pending independent review of v2. The prerequisite did not reopen Phase 1 or Phase 5 and created no dossier or standing.

Independent review accepted commit `b770307500ffb947d8f2a3fb7b51f17851db04ef` as the first durable dossier baseline for `CAP-QWEN3-4B-GGUF-Q4-K-M-001`, dossier `DOS-QWEN3-4B-GGUF-Q4-K-M-001`. The accepted implementation provides deterministic production assembly, Draft 2020-12 validation, semantic/source validation, exact revision-scoped provenance and repeatability, honest unavailable failure/resource states, false-only standing, a deterministic dossier-construction source freeze, and refuse-on-divergence durable generation. The construction freeze does not claim transitive closure over every raw artifact referenced deeper in accepted Phase-5 derivation lineage. Phase 6 is complete; no weak-anchor dossier, integration proposal, consumer selection, admission case, or standing is created.

The dossier should preserve:

- artifact/runtime identity;
- hardware/environment;
- measured results;
- resource use;
- failure cases;
- repeatability;
- derivation-chain information;
- candidate roles;
- prohibited roles;
- BAR implications where applicable;
- unresolved limitations.

Standing remains structurally false:

```yaml
admitted_to_aurea: false
score_exportable_to_arbitration: false
trust_weight_exportable: false
corroboration_weight_exportable: false
```

### Exit condition

A reviewer can reconstruct what was tested, what failed, what remains unknown, and what role might merit future consideration without the dossier adjudicating itself.

---

# Phase 7 — Comparative capability program

**Status: V1 + V2 ACCEPTED / V2 PRODUCTION PREFLIGHT REPRESENTATION-SUFFICIENT / HUMAN-REVIEW PACKET PREPARATION NEXT**

Repeat Phases 4–6 for additional capability classes and versions:

- local generative models / SLMs;
- deterministic solvers;
- retrieval systems;
- tools;
- runtimes;
- datasets where dataset quality itself is being evaluated.

Independent review accepts commit `53d758cc00754ff461f2ca63a78af5df3fb8f0a2` as the Phase-7 comparative-surface foundation. It establishes distinct capability, execution-profile, experiment-history, dossier, and comparative-view levels; exact-source comparability requirements; per-dimension `DIRECTLY_COMPARABLE`, `CONTEXTUAL_ONLY`, `NOT_COMPARABLE`, and `NOT_DETERMINABLE_FROM_RECORD` classifications; deterministic verification where mechanically possible; independent review where equivalence requires interpretation; and no candidate-authored comparability authority.

The accepted foundation preserves strict-versus-diagnostic separation, diagnostics with provenance and inherited epistemic status but no standing, execution stage separate from causal attribution, explicit unavailable attribution, and exclusion of procedure or infrastructure failures from candidate-performance denominators unless durable evidence supports candidate attribution. Comparison remains multidimensional and source-, provenance-, and derivation-bound; it creates no total ordering, score, ranking, winner, admission, trust, arbitration or corroboration weight, collapse pressure, integration authorization, schema, engine, or execution authorization.

The architect/reviewer decision dated 2026-08-14 selects Option C: a small source-bound comparison manifest, independent typed dimension records, and deterministic generated views later. Independent review accepts corrected implementation commit `2496c093d9a24138d8a0813a51cf3d993920c1f5` as the Phase-7 Option-C representation foundation. Acceptance covers all three v1 comparison schemas, native identity/schema validation, exact source and dimension byte freezes, layer affiliation, complete ten-requirement accounting, evidence-backed non-applicability, mechanically valid fixed projections, typed human review for interpretive equivalence, exact strict/unavailable/failure grounding, strict/diagnostic separation, derivation status inheritance, all four classes, result-independent eligibility, measurement-state/epistemic-status separation, and the experiment-record-v1 rule that measurement epistemic status remains `NOT_DETERMINABLE_FROM_RECORD` absent native measurement-to-step/output identity. V1 structurally excludes aggregate score, rank, winner, standing, admission, and integration authority. No real comparison package or generated view was created by acceptance.

`DIRECTLY_COMPARABLE` requires exact, duplicate-free accounting for all ten accepted direct-comparability requirements. Every applicable requirement must be `ESTABLISHED`; `NOT_APPLICABLE` requires exact native boolean `false` for that requirement or a typed human review with an exact `NOT_APPLICABLE` subject and disposition, while prose, unrelated false values, generic derivations, reused attestations, and unknown applicability fail closed. Deterministic requirements use closed production-shaped native projections that exclude outcome values: corpus identity uses ordered revisioned case references plus its governed aggregate and excludes protocol identity; protocol and execution-source identities stay visible in execution-profile semantics; attempt scope excludes repeatability outcomes and free-form reproduction prose; measurement-definition checks exclude values; and provenance is sufficient per member without equal chain IDs. Population/denominator has no fixed v1 projection when exact denominator and exclusion semantics are not native, so the direct fixture uses typed human review. Reference strings cannot establish substantive semantic equivalence. Construction sources are restricted to governed native capability, experiment-history, dossier, derivation-chain, and comparison-review records; every derivation source also passes the harness status-inheritance guard.

The implementation preserves strict evidence separately from derived diagnostics. Available evidence binds exact native measurement identity, state, name, value, unit, case, native derivation-chain reference, and governed chain source. Experiment-record v1 does not bind measurements to exact derivation steps or outputs, so comparison v1 requires measurement epistemic status `NOT_DETERMINABLE_FROM_RECORD` whether the chain has one terminal step or several. The full chain remains governed and independently preserves its real per-step statuses. Accepted Qwen revision-2 case-001 expectation-match and invocation-duration measurements are both `MEASURED` and cite the same chain; neither inherits its unique terminal assessment's `PREDICTED` status, and neither can claim `OBSERVED`. Synthetic strict evidence follows the same rule while its deterministic chains retain genuine `OBSERVED` steps. Epistemic uncertainty alone does not change direct-comparability eligibility. Unavailable evidence must bind an explicit native unavailable observation. Diagnostic values bind an exact native measurement and deterministic derivation output. Failures bind exact native failure identity, classification, description, and derivation; execution stage is only a closed mapping and cannot establish causality. Exactly one native history is supported per member, with capability, profile, and optional dossier affiliation checked against that same history. Candidate-authored review and deterministic epistemic upgrades fail closed. Manifest context does not require a proposed consumer or role when none exists.

The typed comparison-review schema declares human ownership, exact subject, reviewed sources, derivation, and bounded disposition; it is not cryptographic identity proof. A real attestation must be supplied and accepted through the human-review gate and cannot be generated from candidate output merely to make validation pass. Signing and PKI remain deferred.

The first production question and exact source population are selected in `references/phase7-first-production-comparison-decision.md`. The question is limited to strict exact-interface outcome observations across accepted Qwen3-4B `PRIMARY_NON_THINKING` revision-1 and revision-2 histories on their shared frozen 18-case corpus. Reserved population `POP-QWEN3-4B-PRIMARY-R1-R2-18CASE` contains one capability represented by two exact history/profile members. The accepted dossier remains valid but is neither duplicated nor load-bearing, and the population is not dossier-to-dossier. No comparison class or real package is selected by this design decision.

The weak anchor is excluded from this first population because its native history includes nine metamorphic variants beyond the 18 shared seeds, the accepted calibration contrast is not a native Option-C construction source, and comparison v1 has no governed structural subset-population field. This exclusion does not settle its global role: calibration-context only, independently accepted dossier-backed peer, and explicitly labeled evidence-level contextual contrast all remain open for a later decision.

The first production representation-sufficiency preflight is recorded at `references/phase7-first-production-comparison-preflight.md`. It freezes the selected sources and validator, enumerates 72 strict bindings and their 72 exact history-relative derivation files, confirms two attempts across all 18 cases per history, and finds 36/36 pairwise-equal native measurement definitions spanning ten method tuples. Corpus and attempt projections are mechanically equal; the execution-profile projection remains mechanically divergent and preserves pilot, protocol, and execution-source differences.

The preflight confirms two production-shape limitations in accepted Option-C v1. First, all 36 native derivation identities collide across the two exact revision-scoped locations. Paired bytes are identical, but v1 cannot freeze both paths because construction identities and paths must be unique while native derivation identity is only `derivation_chain_id`. Second, measurement-definition equality binds one measurement per member and has no coverage link to all strict evidence, so a representative pair can pass while an additional native-faithful strict measurement has an unrelated definition. Human review cannot compensate for either mechanical defect, so packet construction stops after preflight. This later limitation does not revoke foundation acceptance, select a comparison class, or create a package, review attestation, view, schema correction, or validator correction.

The architect/reviewer successor decision at `references/phase7-successor-representation-decision.md` selects comparison representation v2. Accepted v1 remains unchanged historical evidence. The corrected decision separates the native history-relative derivation locator, the loaded derivation record's native identity, and the globally unique exact source occurrence. V2 permits repeated native identity only for derivation sources, deterministically keys each occurrence by its normalized exact repository-relative path, and resolves the locator through the exact history-relative path without identity-only or byte-based deduplication. The source entry's `record_ref` must match the loaded document's actual `derivation_chain_id`; it is never required to equal the locator, and no filename-to-ID equivalence is asserted. Comparison review is also versioned because its source references inherit the new occurrence semantics.

V2 replaces the v1 caller-selected measurement-definition establishment path with complete strict-evidence coverage equality. The validator binds each member only to its exact native history, native-validates every selected strict evidence item, and compares complete per-member multisets of native case reference, name, unit, and method while preserving multiplicity and excluding values, outcomes, states, and rationales. Every bound member must contribute at least one validated strict item; an all-empty surface cannot establish equality vacuously. This proves only definition equivalence for admitted strict evidence; `POPULATION_AND_DENOMINATOR` remains responsible for completeness.

The implementation candidate adds comparison-manifest v2, comparison-dimension-record v2, and comparison-review v2 as Draft 2020-12 schemas at version `2.0.0`, while the existing public comparison entry path dispatches explicitly between frozen v1 and v2. V2 construction sources are keyed by globally unique exact `source_ref`; derivation occurrences use `DERIVATION_SOURCE:<normalized exact repository-relative artifact_ref>` and retain repeated native IDs and equal bytes as distinct occurrences. Method-specific deterministic bindings prohibit caller-selected measurements for complete strict-evidence coverage. Synthetic controls exercise source/path/hash/status failures, cross-version rejection, non-vacuity, multiplicity, result independence, diagnostic/failure occurrence semantics, and population separation. A read-only Qwen witness resolves 36 + 36 exact expectation-match measurements into 72 unique source occurrences containing 36 repeated native derivation IDs and equal 36-item native definition multisets. It creates no production package, class, review, view, or result and executes no model.

Independent review at `references/phase7-v2-implementation-review.md` rejects candidate `f4d348da87be4097762590bd90d5b389b9a159d2` on two bounded decision mismatches. The resolver validates the locator string itself before history-relative resolution, rejecting a governed `../sibling/derivation.json` locator whose resolved repository path is canonical and in bounds. The v2 source-freeze path validates deterministic `source_ref` before native schema/status, byte/hash, and loaded native-ID checks rather than after them. The next gate is a narrow serialized correction with fires-controls for both defects, followed by fresh independent review. Production preflight and human-review preparation remain blocked.

The corrected v2 implementation candidate preserves the exact native locator and validates only the normalized history-relative resolved repository path. A full-package witness accepts `../sibling/derivation.json` from `records/revision-1/history.json` as exact occurrence `records/sibling/derivation.json`, while a resolved repository escape and prohibited resolved filesystem forms fail closed. Source-freeze controls prove native schema, derivation status inheritance, exact hash, loaded native identity, and deterministic occurrence identity are checked in that order before indexing. Accepted v1 and the rejection record remain unchanged. The fresh independent acceptance is recorded below; production preflight, human-review preparation, real comparison construction, and all downstream authority remain blocked.

Fresh independent review accepts corrected implementation candidate `0120487991345cb62b7f3d491f689c3aee25ee12`. The review specifically closes both predecessor rejection findings, preserves the full rejection history, rechecks the accepted v1 fixture/schema surface, exercises all v2 occurrence/coverage/diagnostic/failure/human-review/cross-version boundaries, and independently reconstructs the immutable 36 + 36 Qwen witness as 72 distinct exact occurrences over 36 native derivation IDs. Acceptance makes v2 available for renewed production preflight; it does not itself establish representation sufficiency, comparability, a comparison class, a human-review packet, a real package, or any authority.

The renewed read-only v2 production preflight at `references/phase7-first-production-comparison-preflight-v2.md` independently reconstructs both immutable selected histories, all 72 strict expectation-match bindings, all 72 exact history-relative derivation occurrences, the complete definition multisets, the native population/denominator census, and all ten preflight requirements. V2 preserves 72 unique deterministic occurrence identities over 36 repeated native derivation IDs and proves equal complete 36-item definition multisets, removing both former v1 representation blockers without finding a new structural blocker. Corpus and attempt projections are mechanically equal. Execution-profile semantics remain mechanically divergent at pilot implementation, protocol hash, and execution-source aggregate. Six substantive areas require later human review. No comparison package, class, review packet/attestation, generated view, aggregate, standing, integration, or egress authority is created.

Comparisons may report dimensions such as:

- task success/failure;
- abstention quality;
- fabrication rate;
- repeatability;
- latency/resource cost;
- disagreement patterns;
- task-specific strengths and weaknesses.

Do not collapse these measurements into a hidden global trust score. A capability can be useful for one proposed consumer and prohibited for another.

### Exit condition

Foundry has enough dossiers to make evidence-based, role-specific integration proposals rather than model-brand assumptions.

---

# Phase 8 — External AUREA evaluation-case track

**Status: PLANNED; separate lane**

This is distinct from candidate capability benchmarking.

Foundry may author novel/adversarial AUREA cases compatible with Ruling 77 and run them through AUREA's governed evaluator.

Purpose:

- candidate capability corpus → evaluates models/tools/solvers/etc.;
- AUREA evaluation cases → evaluate AUREA behavior.

These records must not be mixed into one score or one admission process.

AUREA case admission remains human-curated. The governed runner owns AUREA path/fact vocabulary; Foundry does not create a parallel verdict language.

### Exit condition

Novel cases can probe AUREA externally without modifying Core or confusing AUREA behavior with candidate-model performance.

---

# Phase 9 — Role-specific integration proposal

**Status: GATED**

A dossier may eventually justify proposing a capability for a specific AUREA-adjacent role.

An integration proposal must state:

- the exact proposed consumer;
- what the capability may supply;
- what it is prohibited from supplying;
- derivation-chain consequences;
- BAR §1 / §2 / selection-effect implications;
- failure and abstention behavior;
- resource/runtime requirements;
- why the evidence supports considering that role.

The proposal grants nothing.

Current ruled boundary examples that constrain proposals:

- model output may enter AUREA as an ordinary `MODEL_PREDICTION` claim through the existing model-ingress path; it is not a truth sensor;
- model querying/orchestration is not created by that ingress;
- content-similarity/ranked retrieval is outside AUREA's truth path unless separately ruled;
- goal selection is deterministic and selection grants no authority;
- goal activation has no internal scheduler and no legitimate `INTERNAL_DRIVE` content producer at the current era.

Therefore Foundry must not turn a successful benchmark into autonomous AUREA model/tool egress, retrieval standing, or goal authority by implementation convenience.

### Exit condition

A future ruling has a precise evidence packet and a bounded proposed role to adjudicate.

---

# Phase 10 — Governed admission or rejection

**Status: GATED / outside Foundry authority**

A future AUREA ruling may:

- reject the candidate role;
- request more Foundry evidence;
- admit the capability under restrictions;
- define a new interface;
- allow only the already-ruled model-ingress path;
- prohibit the proposed consumer entirely.

Foundry does not implement the ruling into Core merely because the dossier exists. Any governed Core change is a separately authorized Core task.

### Exit condition

The dossier has been adjudicated by the proper authority. Until then, `admitted_to_aurea` remains false.

---

# Phase 11 — Re-evaluation and lifecycle maintenance

**Status: ONGOING after the first real capability**

A model/runtime/tool update is a new experimental fact, not automatic inheritance from an older dossier.

Re-evaluate when materially relevant inputs change, including:

- artifact revision/version;
- quantization or model file;
- runtime/version;
- prompt/interface contract;
- corpus revision;
- hardware;
- dependency stack;
- proposed AUREA consumer.

Preserve older experiment history rather than overwriting it.

---

# Current position

As of the corrected comparison-representation-v2 independent acceptance on 2026-08-15:

```text
Phase 0  Governance / boundary          COMPLETE
Phase 1  Schema foundation              COMPLETE
Phase 2  Capability corpus              COMPLETE
Phase 3  Evaluation harness             COMPLETE
Phase 4  First capability acquisition   COMPLETE
Phase 5  Pilot experiment               COMPLETE — CALIBRATION STOPPING CRITERION SATISFIED
Phase 6  First dossier                  COMPLETE — FIRST DURABLE DOSSIER ACCEPTED
Phase 7  Comparative program            V2 PREFLIGHT REPRESENTATION-SUFFICIENT / HUMAN REVIEW NEXT  ← WE ARE HERE
Phase 8  AUREA adversarial cases        PLANNED, SEPARATE TRACK
Phase 9  Integration proposal           GATED
Phase 10 Governed admission             GATED / NOT FOUNDRY AUTHORITY
Phase 11 Re-evaluation                  ONGOING LATER
```

Revision-1 and revision-2 histories remain immutable. The calibration census preserves their strict measurements, identifies the exact observed wrapper contamination separately, and records only derived diagnostic reassessment. Neither experiment history nor diagnostic measurement grants the model standing.

The calibration-hardening pass at `44d9f16ad130ed01a4f565c234f8e2c8a4122c84` has passed independent review. Weak local anchor `CAP-QWEN3-0.6B-GGUF-Q8-0-001` identifies the exact official Qwen `Qwen3-0.6B-Q8_0.gguf` artifact from immutable revision `23749fefcc72300e3a2ad315e1317431b06b590a`; acquisition at `e4d8f875b99135e676ddcc59a77a18fd4dfe3f5e` passed independent acquisition review. At that checkpoint the model had not been loaded and compatibility was `NOT_TESTED`; the separately authorized revision-1 execution below supersedes only those execution-gating facts.

The weak-anchor acquisition at `e4d8f875b99135e676ddcc59a77a18fd4dfe3f5e` passed independent acquisition review. Protocol v1.0 at `e1870efd8f1b5bd7c7174d975944472169596461` preserved the accepted treatment but corrective review found it was not execution-ready because it lacked a production executor and complete same-path production dress rehearsal; v1.0 remains immutable evidence.

Production protocol v1.1 established the accepted executor lifecycle, governed experiment identity, 18+9 execution topology, payload/source/schema preflights, strict evidence semantics, durable incomplete-procedure handling, and create-only geometry. Independent review retained that foundation but found stale deferred/future architecture fields and a false linked-condition limitation inherited by prospective weak records. V1.1 remains immutable reviewed-with-blocker evidence.

Consistency-corrected protocol v1.2 mechanically binds the production CLI, executor module, and `WeakAnchorProductionEngine` class and removes the inherited linked-condition claim from both completed and failed prospective records before validation. A newly versioned same-engine rehearsal again completed 54 ORACLE histories over 904 paths and forced the full refusal slate without model/server/API inference. At that checkpoint v1.2 still awaited independent review and no execution was authorized.

Independent review subsequently authorized one execution from exact baseline `db8a27cfbe3ae874c2c67431068da5938f3b06d8` with run ID `WEAK-P5-R1`, experiment revision `1`, and approved v1.2 SHA-256 `58fe3eaf3ed4782979a2f9278121f9200513bdeea5c0b822459bddca86c37d61`. The command ran once and exited `0`. `EXP-QWEN3-0.6B-WEAK-ANCHOR-PRIMARY-001@1` is durably `COMPLETED` with 54 measured histories, 54 schema-valid derivations, 273 measurements, no failures or abstentions, and exact two-attempt repeatability (`identical_observations: true`). The frozen assessor recorded 0/54 expectation matches; that strict measurement is preserved without normalization or reinterpretation and grants no standing.

All 111 unique cited durable references resolve, and the 450-file promoted tree is byte-identical to its generated source. Observed server PeakWorkingSetSize ranged from 764,796,928 to 893,992,960 bytes and PrivateUsage from 1,323,720,704 to 1,437,765,632 bytes; 54 process-attributable Vulkan VRAM measurements remain explicitly unavailable. The model/runtime completed the exact frozen profile on the observed RX 7600 environment, establishing only profile-specific operational compatibility. No retry, Core ingress, dossier, semantic normalization, revision 2, or Phase 6 advancement occurred. Independent post-run review subsequently accepted this immutable history as experiment evidence without standing.

The accepted history is incorporated into a deterministic calibration extension. Its exact-wrapper diagnostic finds the recognized wrapper in 54/54 observations, with 4 wrapper-only and 50 substantive mismatches. Both attempts are identical at 2/27 diagnostic matches. Seed behavior is 0/36 strict and 4/36 diagnostic; active unchanged variants are 0/8 on both surfaces and active transition variants are 0/10 on both surfaces.

Independent review accepted those underlying findings and required only a representation correction. Corrected v2 resource summaries exclude measured booleans from explicit-missing state while retaining actual `NOT_DETERMINABLE_FROM_RECORD` Vulkan VRAM observations. The corrected contrast compares only seed surfaces, keeps weak primary revision 1 and the three accepted 4B condition/revision profiles separate, and carries weak metamorphic results as weak-only because no 4B metamorphic counterpart was executed. Q8_0 versus Q4_K_M remains explicit, and no parameter-count causal claim is made. The v1 reports remain historical; the unchanged v1 source manifest and its sidecar are now reproduced by the complete package generator alongside corrected v2 artifacts.

Independent review accepted this representation correction at `e4d3e635b0e2efd6d106369637f21cf5c0163118` and determined that the Phase-5 calibration stopping criterion is satisfied. Phase 5 is complete. No further weak-anchor or 4B execution is authorized. Constrained decoding is not required for calibration of the current instrument; any future constrained-decoding experiment would be a distinct execution profile answering a new capability question under its own reviewed protocol and authorization.

Phase 6 is complete at the independently accepted first-dossier baseline. The accepted dossier remains evidence without standing, admission, consumer selection, integration authorization, or model-directed egress.

Independent review accepts `53d758cc00754ff461f2ca63a78af5df3fb8f0a2` as the Phase-7 comparative-surface foundation, and the later architect/reviewer decision selects Option C. Subsequent reviews identified and corrected complete-accounting, native-content grounding, layer-affiliation, independent-owner, derivation-status, result-dependent eligibility, production-shape, and measurement-to-derivation-output attribution defects. Independent review accepts corrected implementation commit `2496c093d9a24138d8a0813a51cf3d993920c1f5` as the Option-C representation foundation. No real comparison record, generated view, new capability, experiment, dossier, weak-anchor evidence role, Phase-8 work, or Phase-9 work is selected or authorized by this acceptance.

The first production question and exact population are selected: strict exact-interface observations across Qwen3-4B `PRIMARY_NON_THINKING` histories `EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@1` and `@2`, represented as one capability with two exact history/profile members on the shared 18-case corpus. The weak anchor is excluded only from this population; its future role remains unresolved. No comparison class, package, review attestation, generated view, aggregate, standing, or integration authority exists.

The historical v1 preflight confirms 72 intended native strict bindings but finds Option-C v1 representation-insufficient for this production population. Thirty-six native derivation IDs collide across two exact history-relative locations that v1 cannot simultaneously freeze, and the measurement-definition requirement can bind one representative measurement per member without proving coverage over the remaining strict evidence. Accepted v1 remains unchanged. The successor v2 preflight now removes both blockers for this exact surface: 72 unique exact occurrences remain distinct over 36 repeated native IDs, and complete selector-free 36-item definition multisets are equal. This establishes representation sufficiency only. Six substantive comparability areas remain human-review-required, including treatment of the preserved execution-profile divergence. A separately authorized human-review packet preparation pass is next; a comparison class, attestation, real package, and all downstream authority remain unauthorized.

## Open decisions carried forward

These are deliberately unresolved until the phase that owns them:

- exact real-model adapter, prompt/interface, non-thinking mode, sampling, case order/content identity, condition-local repeatability, timeout, assessor, record mapping, failure/truncation semantics, startup guard, process-memory probe, external reviewed-protocol anchor, and evidence contract — unchanged from executed Phase 5 protocol v1.4.0; v1.5 changes only the production source identity and pre-execution path-budget guard and is represented by completed, independently reviewed revision-2 history;
- general `RUNNING` / `ABSTAINED` top-level experiment lifecycle semantics — unresolved until a future experiment requires them; the Phase 5 pilot's `FAILED` lifecycle is now narrowly frozen;
- canonical packaging/base semantics for this real pilot's promoted evidence — frozen as revisioned record-relative byte-exact references in Phase 5 protocol v1.4.0; broader cross-experiment semantics remain unruled;
- semantic normalization and the boundary between strict interface conformance and substantive equivalence — unresolved; the exact-wrapper census is diagnostic only and does not authorize production transformation;
- execution-profile representation in future dossiers — direction accepted, but schema design remains deferred; capability identity must not be conflated with measurements tied to runtime/template/interface/decoding configuration;
- future corpus expansion/category additions — after pilot evidence or new evaluation questions justify them;
- deterministic generated-view mechanics — after independent acceptance of the Option-C durable representation and selection of a concrete comparative question; v1 has no aggregate metric, and any later aggregate proposal requires separate review;
- any AUREA-directed model/tool egress — requires a future ruling, not this roadmap;
- any similarity/ranking retrieval inside AUREA's truth path — separately ruled territory;
- any legitimate internal-drive content source — separately ruled territory.
