# Qwen3-0.6B weak-anchor experiment design

Status: `FROZEN_AWAITING_INDEPENDENT_REVIEW`. This directory contains a prospective protocol and a no-model rehearsal. It contains no candidate execution and authorizes none.

The frozen profile binds capability `CAP-QWEN3-0.6B-GGUF-Q8-0-001` to execution profile `EXEC-QWEN3-0.6B-Q8-0-PRIMARY-NONTHINK-V1`. Capability identity and execution-profile identity are deliberately distinct. The profile uses the exact acquired Q8_0 artifact, llama.cpp b10330 Windows Vulkan runtime, its embedded Jinja template, the fixed Foundry candidate interface with `/no_think`, publisher-informed non-thinking sampling (`temperature=0.7`, `top_p=0.8`, `top_k=20`, `min_p=0`, `presence_penalty=1.5`), seed `424242`, context `4096`, output cap `256`, and sequential loopback execution on fixed port `18081`.

One condition is frozen. It has two ordered attempts over all 18 accepted seed cases and all nine active, reviewed, candidate-visible metamorphic variants. A temperature-zero condition is not inherited from the historical 4B experiment. No result-dependent tuning is permitted.

Every transformed case is validated against `capability_case` after transformation and before candidate serialization. Variant-aware identities include an exact execution-reference digest; the frozen path-budget guard runs before any future history or model load. The candidate sees only `case_ref`, `input`, and `context`. Expectations and fabrication traps remain evaluator-only.

The rehearsal routes deterministic ORACLE text through the real candidate-message serialization, canonical HTTP request body, strict response extraction, raw observation, frozen deterministic assessor, five-stage derivation schema, reference topology, and identity/path planning. It covers 27 items twice (54 histories), obtains 54/54 control matches, and injects the six governed failure surfaces. Exact local model/runtime hashes and non-inference runtime version/device probes were checked. Model/runtime compatibility remains `NOT_TESTED` because no model was loaded.

Tracked artifacts:

- `protocol/weak-anchor-protocol.v1.json` and its SHA-256 sidecar: the review object.
- `rehearsal/no-model-rehearsal.v1.json` and its SHA-256 sidecar: deterministic calibration evidence with zero standing.

Any future execution must receive the independently reviewed protocol SHA-256 externally through `--approved-protocol-sha256`; there is no default. Digest mismatch refuses before source, payload, output-root, server, model, or candidate work. Independent review and a separate execution authorization are still required.

Ruling 70 remains controlling: any future candidate response entering AUREA is verbatim. This design adds no normalization, wrapper stripping, semantic parser, standing, dossier authority, trust, corroboration, or arbitration weight.
