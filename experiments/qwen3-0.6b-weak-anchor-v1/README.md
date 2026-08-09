# Qwen3-0.6B weak-anchor experiment design

Status: revision 1 is `COMPLETED_ACCEPTED_IMMUTABLE_HISTORY`; independent review accepts the post-run calibration findings and their v2 representation correction. The Phase-5 calibration stopping criterion is satisfied. This weak-anchor experiment/calibration surface is closed unless a later, distinct experiment question justifies reopening it. This directory authorizes no rerun, revision 2, or further model execution.

Protocol v1.0 remains immutable historical evidence from commit `e1870efd8f1b5bd7c7174d975944472169596461`. Corrective review retained its experiment treatment but found it was not execution-ready. Protocol v1.1 at `33c6e8e042af8453dd0f729a392955833334eb9b` established the accepted production foundation, then consistency review found stale architecture bindings and an inherited false linked-condition limitation. V1.2 corrects only those blockers; v1.0 and v1.1 remain unchanged.

The frozen profile binds capability `CAP-QWEN3-0.6B-GGUF-Q8-0-001` to execution profile `EXEC-QWEN3-0.6B-Q8-0-PRIMARY-NONTHINK-V1`. Capability identity and execution-profile identity are deliberately distinct. The profile uses the exact acquired Q8_0 artifact, llama.cpp b10330 Windows Vulkan runtime, its embedded Jinja template, the fixed Foundry candidate interface with `/no_think`, publisher-informed non-thinking sampling (`temperature=0.7`, `top_p=0.8`, `top_k=20`, `min_p=0`, `presence_penalty=1.5`), seed `424242`, context `4096`, output cap `256`, and sequential loopback execution on fixed port `18081`.

One condition is frozen. It has two ordered attempts over all 18 accepted seed cases and all nine active, reviewed, candidate-visible metamorphic variants. A temperature-zero condition is not inherited from the historical 4B experiment. No result-dependent tuning is permitted.

Every transformed case is validated against `capability_case` after transformation and before candidate serialization. Variant-aware identities include an exact execution-reference digest; the frozen path-budget guard runs before any future history or model load. The candidate sees only `case_ref`, `input`, and `context`. Expectations and fabrication traps remain evaluator-only.

The rehearsal routes deterministic ORACLE text through the real candidate-message serialization, canonical HTTP request body, strict response extraction, raw observation, frozen deterministic assessor, five-stage derivation schema, reference topology, and identity/path planning. It covers 27 items twice (54 histories), obtains 54/54 control matches, and injects the six governed failure surfaces. Exact local model/runtime hashes and non-inference runtime version/device probes were checked. Model/runtime compatibility remains `NOT_TESTED` because no model was loaded.

Tracked artifacts:

- `protocol/weak-anchor-protocol.v1.json` and its SHA-256 sidecar: the review object.
- `protocol/weak-anchor-production-protocol.v1.1.json` and its SHA-256 sidecar: the production executor, experiment topology, and actual generated/durable path geometry review object.
- `protocol/weak-anchor-production-protocol.v1.2.json` and its SHA-256 sidecar: the consistency-corrected production binding and one-condition record contract.
- `rehearsal/no-model-rehearsal.v1.json` and its SHA-256 sidecar: deterministic calibration evidence with zero standing.
- `rehearsal/production-engine-dress-rehearsal.v1.json` and its SHA-256 sidecar: the same-path injected-boundary production rehearsal summary, also with zero standing.
- `rehearsal/production-engine-dress-rehearsal.v1.2.json` and its SHA-256 sidecar: the new same-path rehearsal over the exact v1.2 source identity.

The production engine is `src/aurea_foundry/weak_anchor_executor.py`, deliberately entered through `src/run_weak_anchor_pilot.py`; v1.2 pins those paths and the `WeakAnchorProductionEngine` class in its architecture object. Its injected-boundary dress rehearsal traverses the same orchestration code intended for a future authorized execution: one condition, two temporary process attempts, 27 items per attempt, strict extraction, deterministic assessment, derivation construction, measurement evidence, durable failure semantics, and byte-exact create-only promotion. The supported production geometry remains 904 generated and durable paths; with run ID `WEAK-P5-R1`, the longest reviewed path remains 204 characters against the 259-character Windows bound.

Any future execution must receive the independently reviewed protocol SHA-256 externally through `--approved-protocol-sha256`; there is no default. Digest mismatch refuses before source, payload, output-root, server, model, or candidate work. Independent review and a separate execution authorization are still required.

## Revision-1 execution history

Independent review authorized one execution from exact baseline `db8a27cfbe3ae874c2c67431068da5938f3b06d8` with protocol SHA-256 `58fe3eaf3ed4782979a2f9278121f9200513bdeea5c0b822459bddca86c37d61`, run ID `WEAK-P5-R1`, experiment `EXP-QWEN3-0.6B-WEAK-ANCHOR-PRIMARY-001`, and revision `1`. The frozen command ran once and exited `0`; no retry or post-result tuning occurred.

The durable record at `records/EXP-QWEN3-0.6B-WEAK-ANCHOR-PRIMARY-001/revision-1/experiment-record.v1.json` is `COMPLETED` with 54 measured histories, 54 schema-valid derivations, 273 measurements, no failures or abstentions, and `identical_observations: true` across its two attempts. The frozen deterministic assessor recorded 0/54 expectation matches. That measurement is preserved exactly as experiment history, grants no standing, and was not normalized, rescored, stripped, or semantically reinterpreted.

Post-run validation resolved 111 unique durable references and proved that all 450 promoted files are byte-identical to the generated run tree. Observed server PeakWorkingSetSize ranged from 764,796,928 to 893,992,960 bytes and PrivateUsage from 1,323,720,704 to 1,437,765,632 bytes. Each of the 54 process-attributable Vulkan VRAM measurements remains explicitly `NOT_DETERMINABLE_FROM_RECORD`. The exact frozen model/runtime profile completed on the observed RX 7600 environment; this is profile-specific operational compatibility, not standing or a generalized capability conclusion.

No candidate text was sent to AUREA Core or Ruling-70 ingress. No dossier, constrained-decoding pass, semantic-normalization rule, integration proposal, revision 2, or Phase 6 work was created. Independent post-run review accepted revision 1 as immutable experiment evidence without standing.

## Post-run calibration incorporation

The tracked `calibration/` surface binds accepted history source commit `93299fe85974b2f68153de8c14f3d484b8eb49a0`, exact protocol v1.2, the experiment record, 54 ordered observations/assessments/derivations, 18 seed cases, nine active metamorphic identities, and reused accepted Phase-5 calibration artifacts. Missing, added, changed, reordered, or substituted source material fails closed.

The governed strict history remains 0/54. The exact recognized wrapper `<think>\n\n</think>\n\n` occurs in all 54 outputs. Exact-wrapper-only diagnostic reassessment produces 4 `WRAPPER_ONLY_MISMATCH` and 50 `SUBSTANTIVE_MISMATCH` classifications, split identically across attempts at 2 and 25. Seed items produce 4/36 diagnostic matches; unchanged variants produce 0/8 strict and diagnostic matches; transition variants produce 0/10 strict and diagnostic matches.

Independent review accepted the findings and required only a derived-report representation correction. V1 report bytes remain historical evidence. V2 removes a measured-boolean-as-missing defect, preserves unavailable Vulkan VRAM, and replaces the unlike-population contrast with a seed-only, profile-separated representation.

Current tracked calibration package:

- `post-run-calibration-source-manifest.v1.json`: byte-level provenance freeze.
- `post-run-exact-wrapper-diagnostic.v2.json`: corrected resource representation with unchanged per-observation classifications.
- `contrast-qwen3-4b.v2.json`: seed-only, profile-aware contrast preserving three separate 4B condition/revision records and the Q8_0/Q4_K_M confound.
- `post-run-calibration-controls.v2.json`: wrapper, substantive-error, wrong-state, transition, and resource-summary forcing witnesses.

The generator reproduces all four current JSON artifacts and all four SHA-256 sidecars. The source manifest remains v1 because its immutable source population and canonical SHA-256 `62d1a83c60e6c25e6f4f693ddc49b0faecb209599dd2d97ffc34a3782bc994d4` did not change.

These artifacts are derived diagnostics only. They do not replace 0/54, authorize production wrapper stripping, create standing, or authorize revision 2, another model execution, a dossier, or Phase 6.

Independent closeout review accepted the v2 representation correction at `e4d3e635b0e2efd6d106369637f21cf5c0163118`. The accepted record remains 0/54 strict, 54/54 with the recognized exact wrapper, 4 exact-wrapper-only mismatches, and 50 substantive mismatches. Constrained decoding is not required to calibrate this instrument; any future constrained-decoding work would be a separately designed execution profile answering a new capability question under a separately reviewed protocol and authorization. No score, ranking, trust, authority, or standing is created.

Ruling 70 remains controlling: any future candidate response entering AUREA is verbatim. This design adds no normalization, wrapper stripping, semantic parser, standing, dossier authority, trust, corroboration, or arbitration weight.
