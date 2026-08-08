# Foundry Status

## Current phase

PLANNED-lifecycle correction implemented / Awaiting independent re-review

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
- Planned experiments require unresolved start/completion timestamps, empty result collections, and absence of derivation/repeatability claims.
- PLANNED lifecycle forcing tests exercise each prohibited execution/result claim through the real Draft 2020-12 validator.

## PLANNED lifecycle corrective result

The builder correction addresses the remaining independent re-review finding in `experiment-record.v1.schema.json`:

- `status = PLANNED` now requires `started_at` and `completed_at` to use the existing explicit missing-information record.
- `status = PLANNED` now requires `results.measurements`, `case_results`, `failures`, and `abstentions` to be empty.
- The existing prohibition on `derivation_chain_refs` and `repeatability` remains in force.

No new lifecycle condition was added for `RUNNING`, `FAILED`, or `ABSTAINED`. Their lifecycle semantics remain separately undecided.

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
- Independent re-review of the PLANNED lifecycle correction has not occurred.
- Schema foundation has not yet been accepted for corpus authoring.

## Next phase

Independent review of the PLANNED lifecycle correction. Corpus authoring begins only if that review accepts the corrected schema foundation.
