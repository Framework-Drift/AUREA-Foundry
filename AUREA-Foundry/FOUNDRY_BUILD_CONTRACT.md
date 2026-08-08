# Foundry Build Contract

## Purpose

AUREA Foundry is an external capability evaluation environment.

## Boundary

Foundry is not AUREA Core.

## Capability lifecycle

acquire → exercise → evaluate → dossier → future ruling

## Core boundary

- No direct Core imports.
- No access to Core stores.
- No bypass mechanisms.
- No modification of governed Core.

## Model boundary

Models provide candidate assertions and interpretations.

Models do not:

- Determine truth.
- Create standing.
- Write Core stores.
- Provide trust weights.
- Authorize actions.

## Legal model ingress

`ingest_model_assertion` → `process_input`

## State

Model-directed egress is absent.

## Measurement rule

Measurements are experiment history only.

They cannot become:

- Trust weights.
- Arbitration weights.
- Corroboration weights.
- Collapse pressure.
- Architectural authority.

## Derivation rule

Preserve derivation chains. Uncertainty upstream remains visible.

## ABSENT rule

Do not invent missing information to satisfy schemas.

## Dossier defaults

```yaml
admitted_to_aurea: false
score_exportable_to_arbitration: false
trust_weight_exportable: false
corroboration_weight_exportable: false
```
