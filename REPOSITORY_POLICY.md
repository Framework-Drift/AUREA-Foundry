# Purpose

This repository stores Foundry governance, experiments, evaluation artifacts, schemas, and capability dossiers.

This repository is external to AUREA Core.

# Repository Boundary

This repository must never contain:

- AUREA Core source code copied for convenience.
- Core runtime stores.
- Canonical seeds.
- Private credentials.
- Secrets.
- Unapproved external data.
- Generated artifacts that bypass provenance tracking.

# Version Control Rules

- Meaningful changes require commits.
- Commits should represent a coherent change.
- Experimental work must preserve enough history to reconstruct what occurred.
- Destructive history rewriting should be avoided for important records.

# Artifact Rules

Small text artifacts may be stored directly.

External artifacts require recorded provenance.

Large artifacts such as:

- Model weights.
- Datasets.
- Generated binaries.
- Runtime packages.

should normally be represented through manifests containing:

- Exact artifact identity.
- Source.
- Revision or version.
- Hash.
- License.
- Acquisition date.
- Storage location.

Do not commit large artifacts unless explicitly authorized.

# Experiment Records

Experiments should preserve:

- Purpose.
- Hypothesis or evaluation question.
- Environment.
- Hardware.
- Runtime and software versions.
- Exact arguments and parameters.
- Measured results.
- Failure cases.
- Limitations.
- Derivation chain where applicable.

# Dossier Relationship

Capability dossiers are the durable product of Foundry evaluation.

A dossier records evidence.

A dossier does not grant authority.

Default standing remains:

```yaml
admitted_to_aurea: false
score_exportable_to_arbitration: false
trust_weight_exportable: false
corroboration_weight_exportable: false
```

# Remote Repository Rules

- GitHub remote creation requires deliberate authorization.
- Remote identity must be recorded in `FOUNDRY_STATUS.md`.
- No automatic publishing.
- No public release without explicit decision.
