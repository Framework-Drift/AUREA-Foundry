# Foundry Status

## Current phase

Schema foundation corrective implementation re-reviewed / One remaining PLANNED-lifecycle correction before corpus authoring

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
- `requirements.txt` records the current absence of third-party runtime dependencies.
- `requirements-dev.txt` pins `jsonschema==4.26.0`, verified against PyPI during independent re-review.
- Versioned JSON Schema foundations established for capability manifests, experiment records, derivation chains, capability dossiers, capability-evaluation cases, and AUREA evaluation cases.
- The AUREA evaluation-case schema remains anchored to the live Ruling 77 runner field surface without copying its governed path or fact vocabularies.
- Schema validation now uses the real Draft 2020-12 `jsonschema` validator while retaining separate semantic fires-controls for cross-step derivation properties.
- Pre-acquisition manifests can record an explicit unresolved hash without fabrication; acquired artifacts still require a concrete hash.
- Completed experiments require nonempty derivation and repeatability provenance.
- The two original independent-review defects are closed by the corrective implementation.

## Independent re-review finding

The corrective pass is not yet accepted for corpus authoring because one narrower lifecycle inconsistency remains in `experiment-record.v1.schema.json`:

- `status = PLANNED` correctly forbids `derivation_chain_refs` and `repeatability`, but the schema still permits nonempty measured `results` and permits concrete `started_at` / `completed_at` timestamps. A record may therefore claim observations or execution history while simultaneously declaring that the experiment is only planned.

The correction should make the PLANNED state internally honest without over-governing `RUNNING`, `FAILED`, or `ABSTAINED`, whose lifecycle semantics remain separately undecided.

## Not completed

- No capability acquired.
- No model selected.
- No evaluated runtime selected.
- No experiments run.
- No dossiers created.
- No AUREA integration exists.
- No real manifest, experiment, derivation, dossier, or corpus records created.
- No capability-evaluation corpus or external AUREA evaluation case authored.
- Schema foundation has not yet been accepted for corpus authoring.

## Next phase

One narrow `SCHEMA_FOUNDATION` correction: make `PLANNED` experiments unable to claim execution timestamps or nonempty results while preserving the current deliberate non-decision for other experiment statuses. Re-review after that pass; begin corpus authoring only if accepted.
