# Qwen3-4B Phase 5 pilot

This surface contains the frozen, pre-result protocol for the first real Foundry pilot. It does not contain a model result or completed experiment.

`protocol/pilot-protocol.v1.json` fixes the accepted model/runtime identities, all structurally SLM-applicable corpus cases, candidate-visible interface, non-thinking and sampling controls, temporary loopback server architecture, repeatability conditions, deterministic assessment, timeouts, resource plan, derivation, and evidence-promotion convention. Its companion `.sha256` file fixes the exact protocol bytes before inference; the eventual Git commit supplies the repository identity.

## Pre-run gate

A future execution must first pass local integrity preflight for the actual model, runtime archive, and `llama-server.exe`. It must then receive independent approval of this protocol. A mismatch or missing artifact refuses execution.

Normal run material belongs under ignored `outputs/{run_id}/`. A deliberately completed/promoted experiment copies every cited artifact byte-for-byte under `records/{experiment_id}/`, using references relative to that durable record root. Model and runtime payloads remain external and are resolved through their accepted hashes and manifests.

The fixed interface teaches the explicit Foundry uncertainty tokens to every case equally. Results therefore measure application of this candidate interface, not spontaneous discovery of its vocabulary. Measurements grant no standing.

No Qwen load, inference, corpus execution, learned judging, dossier work, or AUREA integration occurred while authoring this protocol.
