# AUREA Foundry Dependencies

This file is the durable dependency contract for the Foundry repository.

## Baseline environment

- Python: 3.12
- Primary local platform: Windows
- Hardware baseline: see `FOUNDRY_BUILD_CONTRACT.md`

## Repository runtime dependencies

Current Foundry repository runtime code requires no third-party Python packages. This is recorded explicitly in `requirements.txt`.

Do not add a package merely because it is convenient. Add a dependency when the repository actually needs it, record it here, and pin it in the appropriate requirements file.

## Development / verification dependencies

Pinned in `requirements-dev.txt`:

- `jsonschema==4.26.0` — validates every versioned JSON Schema against JSON Schema Draft 2020-12 and validates the synthetic/example records with the same real validator. Semantic fires-controls remain separate where schema validation cannot compare cross-record values.

## Capability-specific dependencies

Candidate model runtimes, solver packages, retrieval engines, model weights, datasets, and other evaluated artifacts are **not** automatically global Foundry dependencies.

Record those per capability/experiment with exact identity, version/revision, arguments, source, hash/license where applicable, and environment details. This prevents one experiment's stack from silently becoming a repository-wide assumption.

## Dependency change rule

When adding, removing, or changing a project dependency:

1. inspect the current dependency files first;
2. verify the package/version from its authoritative source;
3. update the appropriate requirements file and this document in the same work unit;
4. state why the dependency is required;
5. run the affected tests;
6. report the dependency change explicitly in the builder report.

No dependency may grant epistemic standing or architectural authority. Dependencies are execution machinery only.
