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

Comparison v1 advertises only governed construction-source kinds with native identity rules: capability manifests use `capability_id`; experiment histories use `experiment_id@revision`; dossiers use `dossier_id@revision`; and derivation chains use `derivation_chain_id`. Each source must validate against the matching governed schema before its identity is accepted. Execution-profile references are fixed `#execution-profile-v1` views of exact hashed native experiment histories, not independent self-asserting source records. Diagnostic algorithms and independent reviews are carried through governed derivation chains; arbitrary wrappers are unsupported.

`DIRECTLY_COMPARABLE` requires complete duplicate-free accounting for all ten accepted requirement IDs. Deterministic establishment uses `EXACT_BOUND_NATIVE_JSON_EQUALITY`: each requirement owns a narrow fixed ordered set of native experiment fields/subtrees, one binding per population member must resolve that exact set, and canonical JSON values are compared without requiring comparison-only fields in historical evidence. An unrelated equal field cannot establish a requirement. Substantive equivalence remains an independent interpretive-review path with exact source and derivation provenance. `NOT_APPLICABLE` is not authorized by its explanatory reason: it must bind exact boolean `false` at the fixed native experiment-protocol path `/parameters/requirement_applicability/<requirement-id>`, or carry an independent interpretive review with source and derivation lineage. Unknown applicability prevents direct comparability.

Comparison v1 has no aggregate or generated-view schema. Closed vocabularies refuse score, rank, winner, trust, standing, admission, integration, automatic role/consumer selection, and other authority-bearing convenience fields. Generated views remain a later deterministic projection over reviewed durable records, not an evidence store.

No schema grants standing, trust, arbitration weight, corroboration weight, goal authority, or architectural authority. Unsupported or missing information remains explicit rather than fabricated.
