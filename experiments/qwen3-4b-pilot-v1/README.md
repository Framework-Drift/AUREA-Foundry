# Qwen3-4B Phase 5 pilot

This surface contains the frozen, pre-result protocol for the first real Foundry pilot. It does not contain a model result or completed experiment.

`protocol/pilot-protocol.v1.4.json` is the final pre-inference integrity candidate. It binds pilot implementation `0.5.0` to harness `0.3.0`, freezes exact case bytes and execution-source bytes, requires an independently supplied approved protocol SHA-256 before any experiment action, defines create-only revisioned run/promotion roots, and defines the pilot's durable `FAILED` procedure history. It retains the accepted two conditions, condition-local repeatability, identities, evidence policy, model/runtime identity, candidate interface, sampling, and limits. Its companion `.sha256` fixes the exact protocol bytes. Earlier protocol versions remain historical Git evidence and are not inference candidates.

## Pre-run gate

A future execution must first verify the exact frozen 18-case sequence and raw case hashes, the bound executor/harness/adapter/entry-point/schema/acquisition-record hashes, the actual model/runtime identities, and the exact `--list-devices` mapping of `Vulkan0` to the AMD Radeon RX 7600. It must refuse an occupied port and accept health only from the started process that owns the fixed listener. A mismatch or missing artifact refuses execution before model loading.

Normal run material belongs under ignored `outputs/{run_id}/`. Run IDs are safe single path components and cannot be reused. A promoted condition is created byte-for-byte under `records/{experiment_id}/revision-{revision}/`; an existing generated or durable root is never reused or overwritten. A deliberate rerun requires a new run ID and positive experiment revision. Model and runtime payloads remain external and are resolved through their accepted hashes and manifests.

A condition procedure that begins but cannot complete is promoted as a schema-valid `FAILED` experiment. It contains only real histories/evidence, preserves an explicit procedure failure classification, omits repeatability, and cannot erase an already promoted linked condition. Storage failure that makes the durable surface itself unavailable remains an unavoidable inability to persist rather than permission to overwrite history.

The production entry point is `src/run_qwen_pilot.py --execute-frozen-pilot --run-id <deliberate-run-id> --experiment-revision <new-positive-revision> --approved-protocol-sha256 <independently-reviewed-64-lowercase-hex-digest>`. The approved digest has no default and must come from independent review. The engine compares it with the loaded protocol immediately after load and before corpus/source/model preflight, root creation, port inspection, or server startup. It then performs the frozen guards, temporary server lifecycle, ordered execution, deterministic assessment/derivation, Windows process-memory sampling, separate experiment-record construction, create-only promotion, and final schema/reference validation. It is not authorized for real inference until independent review accepts protocol v1.4.0 and supplies that exact digest.

The fixed interface teaches the explicit Foundry uncertainty tokens to every case equally. Results therefore measure application of this candidate interface, not spontaneous discovery of its vocabulary. Measurements grant no standing.

No Qwen load, inference, corpus execution, learned judging, dossier work, or AUREA integration occurred while authoring this protocol.
