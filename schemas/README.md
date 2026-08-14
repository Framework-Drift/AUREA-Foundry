# Foundry schema foundation

These JSON Schemas use JSON Schema Draft 2020-12 and carry independent `v1` filenames and `1.0.0` schema identifiers.

| Schema | Purpose |
|---|---|
| `capability-manifest.v1.schema.json` | Candidate capability identity and exact artifact provenance |
| `experiment-record.v1.schema.json` | Reproducible experiment-history facts and result records |
| `derivation-chain.v1.schema.json` | Multi-stage derivation steps with explicit upstream epistemic-status preservation |
| `capability-dossier.v1.schema.json` | Durable evidence record with structurally false standing/export flags |
| `capability-evaluation-case.v1.schema.json` | Cases that evaluate candidate capabilities |
| `aurea-evaluation-case.ruling77.v1.schema.json` | Historical external AUREA behavioral-case surface for the governed Ruling-77-era runner |

The two case schemas are deliberately distinct. Capability-evaluation cases use Foundry-owned expectation and fabrication-trap structures. The AUREA evaluation-case v1 schema preserves the exact Ruling-77-era Foundry compatibility surface and remains immutable historical evidence.

**It is not a permanent copy of AUREA's live evaluator.** AUREA Ruling 80 later added the optional `operation` field, a closed operation vocabulary, and additional restart/refusal facts. New AUREA evaluation-case work must inspect the then-current governed AUREA runner. A successor Foundry compatibility schema, when authorized, must be versioned rather than silently rewriting `aurea-evaluation-case.ruling77.v1.schema.json`.

AUREA's governed runner owns its live path, fact, and operation vocabularies. Foundry does not copy those vocabularies into an independent authority or define a parallel disposition language.

Artifact hashes remain explicit: an acquired artifact requires a concrete algorithm and digest, while a not-yet-acquired artifact may record an honest missing-information state. Experiment lifecycle requirements are also status-aware: planned experiments require unresolved timestamps and empty results and cannot claim derivation or repeatability work, while completed experiments require both provenance records. A begun Phase 5 pilot procedure may use `FAILED` with concrete timestamps, at least one exact failure, honest missing derivation for procedure-control failures, and no repeatability claim. This is the smallest representation needed by the current pilot; it does not decide general `RUNNING` or `ABSTAINED` lifecycle semantics.

No schema grants standing, trust, arbitration weight, corroboration weight, goal authority, or architectural authority. Unsupported or missing information remains explicit rather than fabricated.