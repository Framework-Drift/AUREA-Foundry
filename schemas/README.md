# Foundry schema foundation

These JSON Schemas use JSON Schema Draft 2020-12 and carry independent `v1` filenames and `1.0.0` schema identifiers.

| Schema | Purpose |
|---|---|
| `capability-manifest.v1.schema.json` | Candidate capability identity and exact artifact provenance |
| `experiment-record.v1.schema.json` | Reproducible experiment-history facts and result records |
| `derivation-chain.v1.schema.json` | Multi-stage derivation steps with explicit upstream epistemic-status preservation |
| `capability-dossier.v1.schema.json` | Durable evidence record with structurally false standing/export flags |
| `capability-dossier.v2.schema.json` | Versioned dossier correction for unavailable failure provenance, history-scoped repeatability, and measured-or-missing resources |
| `capability-evaluation-case.v1.schema.json` | Cases that evaluate candidate capabilities |
| `aurea-evaluation-case.ruling77.v1.schema.json` | Historical external AUREA behavioral-case surface for the governed Ruling-77-era runner |
| `comparison-manifest.v1.schema.json` | Small source-bound Phase-7 comparison package and ordered dimension-record composition |
| `comparison-dimension-record.v1.schema.json` | Sparse typed per-dimension/per-population comparison evidence and comparability |

The two case schemas are deliberately distinct. Capability-evaluation cases use Foundry-owned expectation and fabrication-trap structures. The AUREA evaluation-case v1 schema preserves the exact Ruling-77-era Foundry compatibility surface and remains immutable historical evidence.

**It is not a permanent copy of AUREA's live evaluator.** AUREA Ruling 80 later added the optional `operation` field, a closed operation vocabulary, and additional restart/refusal facts. New AUREA evaluation-case work must inspect the then-current governed AUREA runner. A successor Foundry compatibility schema, when authorized, must be versioned rather than silently rewriting `aurea-evaluation-case.ruling77.v1.schema.json`.

AUREA's governed runner owns its live path, fact, and operation vocabularies. Foundry does not copy those vocabularies into an independent authority or define a parallel disposition language.

Artifact hashes remain explicit: an acquired artifact requires a concrete algorithm and digest, while a not-yet-acquired artifact may record an honest missing-information state. Experiment lifecycle requirements are also status-aware: planned experiments require unresolved timestamps and empty results and cannot claim derivation or repeatability work, while completed experiments require both provenance records. A begun Phase 5 pilot procedure may use `FAILED` with concrete timestamps, at least one exact failure, honest missing derivation for procedure-control failures, and no repeatability claim. This is the smallest representation needed by the current pilot; it does not decide general `RUNNING` or `ABSTAINED` lifecycle semantics.

The Phase-7 comparison schemas implement Option C: a manifest binds exact construction-source and ordered dimension-record bytes, while each dimension preserves its exact population, execution profiles, experiment histories, comparability requirements, strict evidence, separate diagnostics, derivations, missing states, and failure stage/attribution axes. Cross-record identity, source membership, byte hashes, and interpretive-review preservation are enforced by the narrow deterministic validator in `src/aurea_foundry/comparison.py`. Proposed consumer or role context is optional and is never synthesized by validation.

For v1, every construction source must be a JSON object whose own top-level `record_ref` exactly matches the manifest label; a hash-valid source without a determinable matching identity is refused. `DIRECTLY_COMPARABLE` requires complete duplicate-free accounting for all ten accepted requirement IDs. Applicable requirements must be `ESTABLISHED`; `NOT_APPLICABLE` must be explicit and reasoned. Deterministic establishment uses `EXACT_BOUND_JSON_FACT_EQUALITY`: one binding per population member resolves a closed requirement-specific fact from the exact hashed source, requires `DETERMINISTIC_RECORDED_FACT` grounding, and compares the JSON values exactly. Independent interpretive establishment remains a separate reviewed path.

Comparison v1 has no aggregate or generated-view schema. Closed vocabularies refuse score, rank, winner, trust, standing, admission, integration, automatic role/consumer selection, and other authority-bearing convenience fields. Generated views remain a later deterministic projection over reviewed durable records, not an evidence store.

No schema grants standing, trust, arbitration weight, corroboration weight, goal authority, or architectural authority. Unsupported or missing information remains explicit rather than fabricated.
