# Foundry Status

## Current phase

Schema foundation corrective implementation complete / Awaiting independent re-review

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
- `requirements-dev.txt` pins the current schema-validation dependency.
- Versioned JSON Schema foundations established for capability manifests, experiment records, derivation chains, capability dossiers, capability-evaluation cases, and AUREA evaluation cases.
- The AUREA evaluation-case schema is anchored to the live Ruling 77 runner field surface without copying its governed path or fact vocabularies.
- Initial schema tests and fires-controls established.
- Pre-acquisition manifests can record an explicit unresolved hash without fabrication; acquired artifacts still require a concrete hash.
- Planned experiments cannot claim unperformed derivation or repeatability work; completed experiments require both provenance records.
- Every schema now passes Draft 2020-12 `check_schema` validation through `jsonschema==4.26.0`.
- Synthetic records and lifecycle negative witnesses now run through the real Draft 2020-12 validator.

## Corrective pass result

The corrective implementation addresses both independent review findings:

1. `capability-manifest.v1.schema.json` keeps `hash` explicit but permits a missing-information record when `acquisition.status = NOT_ACQUIRED`; `ACQUIRED` still requires a concrete algorithm and digest.
2. `experiment-record.v1.schema.json` forbids derivation-chain and repeatability claims while `PLANNED`, and requires both nonempty provenance records when `COMPLETED`.

The repository-authored partial validator has been replaced by `jsonschema==4.26.0` for Draft 2020-12 meta-schema and instance validation. Separate semantic fires-controls still verify derivation-status inheritance across steps, which JSON Schema cannot compare by value.

This builder pass does not mark the schema foundation accepted; independent re-review remains required before corpus authoring.

## Not completed

- No capability acquired.
- No model selected.
- No evaluated runtime selected.
- No experiments run.
- No dossiers created.
- No AUREA integration exists.
- No real manifest, experiment, derivation, dossier, or corpus records created.
- No capability-evaluation corpus or external AUREA evaluation case authored.
- Independent re-review of the schema corrective implementation has not occurred.

## Next phase

Independent review of the `SCHEMA_FOUNDATION` corrective implementation. Corpus authoring begins only if that review accepts the corrected foundation.
