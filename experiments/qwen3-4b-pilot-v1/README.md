# Qwen3-4B Phase 5 pilot

This surface contains the frozen protocol and durable revision-1 records for the first real Foundry pilot. The records are measured experiment history only; they grant no standing and await independent post-run review.

`protocol/pilot-protocol.v1.4.json` is the final pre-inference integrity candidate. It binds pilot implementation `0.5.0` to harness `0.3.0`, freezes exact case bytes and execution-source bytes, requires an independently supplied approved protocol SHA-256 before any experiment action, defines create-only revisioned run/promotion roots, and defines the pilot's durable `FAILED` procedure history. It retains the accepted two conditions, condition-local repeatability, identities, evidence policy, model/runtime identity, candidate interface, sampling, and limits. Its companion `.sha256` fixes the exact protocol bytes. Earlier protocol versions remain historical Git evidence and are not inference candidates.

## Frozen execution gate

A future execution must first verify the exact frozen 18-case sequence and raw case hashes, the bound executor/harness/adapter/entry-point/schema/acquisition-record hashes, the actual model/runtime identities, and the exact `--list-devices` mapping of `Vulkan0` to the AMD Radeon RX 7600. It must refuse an occupied port and accept health only from the started process that owns the fixed listener. A mismatch or missing artifact refuses execution before model loading.

Normal run material belongs under ignored `outputs/{run_id}/`. Run IDs are safe single path components and cannot be reused. A promoted condition is created byte-for-byte under `records/{experiment_id}/revision-{revision}/`; an existing generated or durable root is never reused or overwritten. A deliberate rerun requires a new run ID and positive experiment revision. Model and runtime payloads remain external and are resolved through their accepted hashes and manifests.

A condition procedure that begins but cannot complete is promoted as a schema-valid `FAILED` experiment. It contains only real histories/evidence, preserves an explicit procedure failure classification, omits repeatability, and cannot erase an already promoted linked condition. Storage failure that makes the durable surface itself unavailable remains an unavoidable inability to persist rather than permission to overwrite history.

The production entry point is `src/run_qwen_pilot.py --execute-frozen-pilot --run-id <deliberate-run-id> --experiment-revision <new-positive-revision> --approved-protocol-sha256 <independently-reviewed-64-lowercase-hex-digest>`. The approved digest has no default and must come from independent review. The engine compares it with the loaded protocol immediately after load and before corpus/source/model preflight, root creation, port inspection, or server startup. It then performs the frozen guards, temporary server lifecycle, ordered execution, deterministic assessment/derivation, Windows process-memory sampling, separate experiment-record construction, create-only promotion, and final schema/reference validation.

## Revision 1 execution

The first authorized run used reviewed baseline `a8df14cac8b63d78576b4a083cc2f9608faf310f`, run ID `QWEN3-4B-PILOT-20260808-R1`, revision `1`, and approved protocol digest `279b1f20d6b805d262dce1db68105f051c919d506782ade2d4bded2ede2e182d`. It was invoked once with zero retries and no post-result tuning.

- `records/EXP-QWEN3-4B-FOUNDATION-PRIMARY-001/revision-1/` is `COMPLETED`: 36 measured histories, 36 generative `PREDICTED` derivations, 183 measurements, no failures or abstentions, and `identical_observations: true` across its two attempts. Its 36 deterministic expectation measurements are all mismatch; this is a recorded comparison, not a learned judgment or standing decision.
- `records/EXP-QWEN3-4B-FOUNDATION-TEMPZERO-001/revision-1/` is `FAILED`: the first raw observation reports `FileNotFoundError` for its candidate-message evidence path, after which the procedure recorded `FAILED_EXECUTOR` / `PilotProtocolError: failed real-model observation lacks durable evidence`. It has zero completed case histories, two procedure measurements, preserved abort/server evidence, and no derivation or repeatability. Attempt 2 was not invoked.

Both experiment records pass the governed schema, all 36 primary derivations pass their schema, cited durable references resolve, and the promoted trees are byte-identical to their generated sources (270 primary files and 13 temperature-zero files). Peak process-attributable Vulkan VRAM remains explicitly `NOT_DETERMINABLE_FROM_RECORD`.

The fixed interface teaches the explicit Foundry uncertainty tokens to every case equally. Results therefore measure application of this candidate interface, not spontaneous discovery of its vocabulary. Measurements grant no standing.

No retry, tuning, dossier work, AUREA integration, or Phase 6 advancement is authorized before independent post-run review.
