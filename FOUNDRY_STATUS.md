# Foundry Status

## Current phase

Schema foundation implemented / Independent review found corrective work before corpus authoring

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

## Independent schema review findings

The schema foundation is not yet accepted for corpus authoring. Review found two lifecycle/ABSENT defects that the current green tests do not exercise:

1. `capability-manifest.v1.schema.json` permits `acquisition.status = NOT_ACQUIRED` while requiring a concrete artifact hash digest. For artifacts whose checksum is not knowable before acquisition, this can force a fabricated value instead of an honest unresolved state.
2. `experiment-record.v1.schema.json` permits `status = PLANNED` while requiring a nonempty derivation-chain reference set and repeatability with `attempt_count >= 1`. A genuinely planned experiment has not yet produced either fact, so the schema can force records of work that has not occurred.

The current schema test helper validates only an exercised subset of JSON Schema. `jsonschema==4.26.0` is now declared as a development dependency so the corrective pass can add full Draft 2020-12 schema/meta-schema validation while retaining separate semantic fires-controls for cross-record/derivation properties.

## Not completed

- No capability acquired.
- No model selected.
- No evaluated runtime selected.
- No experiments run.
- No dossiers created.
- No AUREA integration exists.
- No real manifest, experiment, derivation, dossier, or corpus records created.
- No capability-evaluation corpus or external AUREA evaluation case authored.
- Schema foundation corrective review is not yet closed.

## Next phase

`SCHEMA_FOUNDATION` corrective pass: repair the pre-acquisition/planned-experiment honesty defects, validate all schemas with the declared Draft 2020-12 validator, preserve semantic derivation fires-controls, and re-run the full Foundry suite. Corpus authoring begins only after that review closes.
