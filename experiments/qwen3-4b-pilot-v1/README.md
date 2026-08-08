# Qwen3-4B Phase 5 pilot

This surface contains the frozen protocols and durable revision-1 records for the first real Foundry pilot. Independent post-run review accepts both revision-1 records as immutable experiment history; they grant no standing. The corrected v1.5 instrument awaits independent review and has no inference authorization.

`protocol/pilot-protocol.v1.4.json` is the reviewed and executed revision-1 protocol. `protocol/pilot-protocol.v1.5.json` freezes the post-run path-budget correction, binds implementation `0.6.0` to harness `0.3.0`, and has SHA-256 `5971ec9a3eca436316d11cccf18e699763748e0dbbc8b08cd146ba7b6bdb73fc`. Earlier versions remain historical Git evidence and are not silently mutated.

## Frozen execution gate

A future execution must first verify the exact frozen 18-case sequence and raw case hashes, the bound executor/harness/adapter/entry-point/schema/acquisition-record hashes, the actual model/runtime identities, and the exact `--list-devices` mapping of `Vulkan0` to the AMD Radeon RX 7600. It must refuse an occupied port and accept health only from the started process that owns the fixed listener. A mismatch or missing artifact refuses execution before model loading.

Before those checks, v1.5 mechanically enumerates every planned generated and durable evidence path after external protocol approval. It covers 1,088 paths across both conditions, both attempts, and all cases, with a frozen 259-character absolute Windows path budget and 255-character component budget. An unsafe path aborts before root creation, model/runtime preflight, port/server startup, transport, or case invocation and creates no experiment history.

Normal run material belongs under ignored `outputs/{run_id}/`. Run IDs are safe single path components and cannot be reused. A promoted condition is created byte-for-byte under `records/{experiment_id}/revision-{revision}/`; an existing generated or durable root is never reused or overwritten. A deliberate rerun requires a new run ID and positive experiment revision. Model and runtime payloads remain external and are resolved through their accepted hashes and manifests.

A condition procedure that begins but cannot complete is promoted as a schema-valid `FAILED` experiment. It contains only real histories/evidence, preserves an explicit procedure failure classification, omits repeatability, and cannot erase an already promoted linked condition. Storage failure that makes the durable surface itself unavailable remains an unavoidable inability to persist rather than permission to overwrite history.

The production entry point is `src/run_qwen_pilot.py --execute-frozen-pilot --run-id <deliberate-run-id> --experiment-revision <new-positive-revision> --approved-protocol-sha256 <independently-reviewed-64-lowercase-hex-digest>`. The approved digest has no default and must come from independent review. The engine compares it with the loaded protocol immediately after load and before corpus/source/model preflight, root creation, port inspection, or server startup. It then performs the frozen guards, temporary server lifecycle, ordered execution, deterministic assessment/derivation, Windows process-memory sampling, separate experiment-record construction, create-only promotion, and final schema/reference validation.

## Revision 1 execution

The first authorized run used reviewed baseline `a8df14cac8b63d78576b4a083cc2f9608faf310f`, run ID `QWEN3-4B-PILOT-20260808-R1`, revision `1`, and approved protocol digest `279b1f20d6b805d262dce1db68105f051c919d506782ade2d4bded2ede2e182d`. It was invoked once with zero retries and no post-result tuning. Independent post-run review accepts both resulting records as immutable history.

- `records/EXP-QWEN3-4B-FOUNDATION-PRIMARY-001/revision-1/` is `COMPLETED`: 36 measured histories, 36 generative `PREDICTED` derivations, 183 measurements, no failures or abstentions, and `identical_observations: true` across its two attempts. Its 36 deterministic expectation measurements are all mismatch; this is a recorded comparison, not a learned judgment or standing decision.
- `records/EXP-QWEN3-4B-FOUNDATION-TEMPZERO-001/revision-1/` is `FAILED`: the first raw observation reports `FileNotFoundError` for its candidate-message evidence path, after which the procedure recorded `FAILED_EXECUTOR` / `PilotProtocolError: failed real-model observation lacks durable evidence`. It has zero completed case histories, two procedure measurements, preserved abort/server evidence, and no derivation or repeatability. Attempt 2 was not invoked.

Both experiment records pass the governed schema, all 36 primary derivations pass their schema, cited durable references resolve, and the promoted trees are byte-identical to their generated sources (270 primary files and 13 temperature-zero files). Peak process-attributable Vulkan VRAM remains explicitly `NOT_DETERMINABLE_FROM_RECORD`.

## v1.5 path-budget correction

A no-inference witness reproduces the defect: under the old output root and run-ID geometry, the primary candidate-message path is 245 characters and succeeds, while the temperature-zero equivalent is 266 characters and fails. The supported Windows environment succeeds through 259 characters and fails at 260. The new guard therefore rejects the old 26-character run ID at the reviewed checkout depth and reports a maximum safe run-ID length of 19 characters.

The v1.5 correction changes no candidate behavior or result interpretation. Model/runtime identity, corpus, prompt, reasoning controls, uncertainty tokens, sampling, seed, context/output limits, retries, assessors, derivation, promotion, and failed-history semantics remain unchanged. The execution-source aggregate is `d4be9428807271533bb9f3e3702007248d129c5067c4f9475643fd62832e191f`.

The fixed interface teaches the explicit Foundry uncertainty tokens to every case equally. Results therefore measure application of this candidate interface, not spontaneous discovery of its vocabulary. Measurements grant no standing.

No model load, server start, real case, revision-2 execution, retry, tuning, dossier work, AUREA integration, or Phase 6 advancement is authorized before independent review of v1.5 and a separate execution decision.
