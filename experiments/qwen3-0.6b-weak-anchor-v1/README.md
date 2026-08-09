# Qwen3-0.6B weak-anchor experiment design

Status: production protocol v1.2 is `FROZEN_AWAITING_INDEPENDENT_REVIEW`. This directory contains prospective protocols and no-model rehearsal evidence. It contains no candidate execution and authorizes none.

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

Ruling 70 remains controlling: any future candidate response entering AUREA is verbatim. This design adds no normalization, wrapper stripping, semantic parser, standing, dossier authority, trust, corroboration, or arbitration weight.
