# Qwen3-4B Phase 5 pilot

This surface contains the frozen, pre-result protocol for the first real Foundry pilot. It does not contain a model result or completed experiment.

`protocol/pilot-protocol.v1.2.json` is the production-engine pre-run candidate. It binds pilot implementation `0.3.0` to harness `0.3.0`, freezes the deterministic experiment-record mapping, and retains the accepted two linked condition records, within-condition repeatability signatures, condition-aware identities, failure derivations, startup guards, evidence policy, model/runtime identity, cases, interface, sampling, and limits. Its companion `.sha256` fixes the exact protocol bytes. Earlier protocol versions remain historical Git evidence and are not inference candidates.

## Pre-run gate

A future execution must first pass local integrity preflight for the actual model, runtime archive, `llama-server.exe`, and the exact `--list-devices` mapping of `Vulkan0` to the AMD Radeon RX 7600. It must refuse an occupied port and accept health only from the started process that owns the fixed listener. It must then receive independent approval of this corrected protocol. A mismatch or missing artifact refuses execution.

Normal run material belongs under ignored `outputs/{run_id}/`. A deliberately completed/promoted experiment copies every cited artifact byte-for-byte under `records/{experiment_id}/`, using references relative to that durable record root. Model and runtime payloads remain external and are resolved through their accepted hashes and manifests.

The production entry point is `src/run_qwen_pilot.py --execute-frozen-pilot --run-id <deliberate-run-id>`. It performs preflight, temporary server lifecycle, ordered execution, deterministic assessment/derivation, Windows process-memory sampling, separate experiment-record construction, byte-exact promotion, and final schema/reference validation. It is not authorized for real inference until independent review accepts protocol v1.2.0.

The fixed interface teaches the explicit Foundry uncertainty tokens to every case equally. Results therefore measure application of this candidate interface, not spontaneous discovery of its vocabulary. Measurements grant no standing.

No Qwen load, inference, corpus execution, learned judging, dossier work, or AUREA integration occurred while authoring this protocol.
