# Phase 7 comparison representation v2 implementation review

**Result:** REJECTED / CORRECTION REQUIRED

**Lane:** `SCHEMA_FOUNDATION / INDEPENDENT_REVIEW`

**Reviewer identity:** `/root/phase7_v2_reviewer`

**Candidate:** `f4d348da87be4097762590bd90d5b389b9a159d2`

**Independently inspected parent:** `c2609d198268b477b6e647a1d55e2a2e0dffa31f`

**Live checkpoints rechecked:** Foundry local and remote `main` at the candidate; AUREA remote `main` at `86f514875a8e49cbaa282cc990829a9953fbbd82`.

## Scope and preserved foundation

The candidate has the stated single parent and changes only the two Phase-7 status/roadmap files, three new v2 comparison schemas, the existing comparison engine, one dedicated v2 test module, and v2-only synthetic fixtures. It changes no dependency, v1 comparison schema, accepted v1 fixture, experiment history, dossier, corpus, M5-alpha or M5-beta record, AUREA/Core surface, or generated comparison package/review/view/result artifact.

The accepted v1 schemas remain byte-identical across parent and candidate and retain the expected SHA-256 values:

- manifest: `2f5d857b819e0e58cee92ae56ff6a75a801da4b2123e7dcf263c235715303ecf`;
- dimension: `f6e5a740df5d0ea333028b33e978ecc2da1272b26be0b42f5754a1a2291ca829`;
- review: `9508cf22dc33917eea9a08fbbc7fe59471be48a67eb89ab81671f9604e1b955f`.

All 22 pre-existing v1 fixture paths retain identical Git blobs. The v1 suite passes 36/36 through v1 dispatch.

The three new Draft 2020-12 schemas pass independent `Draft202012Validator.check_schema` and carry the required `2.0.0` constants and exact identities:

- `urn:aurea-foundry:schema:comparison-manifest:2.0.0`;
- `urn:aurea-foundry:schema:comparison-dimension-record:2.0.0`;
- `urn:aurea-foundry:schema:comparison-review:2.0.0`.

The manifest construction-source shape contains exactly the required occurrence fields. Schema closure and semantic validation introduce no aggregate, rank, winner, standing, admission, integration, or weight authority.

## Findings that pass

The v2 source index is keyed by `source_ref`; `source_ref` and `artifact_ref` are unique; repeated `record_ref` is permitted only for derivation occurrences; non-derivation and derivation occurrence identities are deterministic; each occurrence's bytes and native identity are independently checked; and two same-ID, same-byte derivations coexist in memory without identity or byte deduplication.

Strict evidence preserves the native locator separately from the exact occurrence and loaded native `derivation_chain_id`. The implementation does not infer native identity from filename, stem, regular expression, locator text, another revision, or byte equality. Diagnostics and failures use occurrence references, preserve native history provenance, and keep execution stage separate from causal attribution.

V2 excludes `NATIVE_MEASUREMENT_DEFINITION_EQUALITY`. The coverage method accepts only `{member_ref, source_ref}`, runs after normal strict native grounding, preserves multiplicity, projects exactly native `case_ref` (including null), `name`, `unit`, and `method`, and refuses all-empty or one-member-empty coverage. Paired removal can leave coverage equal while `POPULATION_AND_DENOMINATOR` remains independently unestablished.

Comparison review v2 remains human-owned and exactly bounded: `HUMAN`, `INDEPENDENT_COMPARABILITY_REVIEWER`, relationship `NONE`, and disposition `ESTABLISHED` or `NOT_APPLICABLE`. Cross-version manifest/dimension/review combinations and unknown comparison versions fail closed. Native dossier v1/v2 selection remains independent of comparison representation version.

The dedicated fires-controls create the named duplicate, substitution, schema/status/hash, path, cross-version, selector, multiplicity, definition-divergence, non-vacuity, grounding, diagnostic/failure, and population-separation failures. They do not, however, exercise the governed noncanonical-locator/canonical-resolved-path case below.

## Correction-required findings

### 1. The resolver adds an unruled canonical-locator restriction

`src/aurea_foundry/comparison.py`, `resolve_native_derivation_source_ref`, first calls `_canonical_v2_repository_ref(native_derivation_ref, "native derivation locator")` and then requires the unnormalized joined path itself to be canonical.

The corrected decision requires the opposite order: preserve the exact native locator, resolve it relative to the exact history artifact directory, then normalize and validate the resulting repository-relative artifact path. It does not require the locator string itself to be canonical.

An independent governed witness using locator `../sibling/derivation.json` from `records/revision-1/history.json` resolves to canonical in-repository path `records/sibling/derivation.json`, but the candidate rejects it immediately as `non-canonical native derivation locator`. This is an additional unruled restriction and therefore resolves the required adjudication as option B.

Minimal correction: preserve the locator unchanged, resolve and normalize the joined history-relative path first, validate that normalized repository-relative result under the v2 path contract, and add a full-package fires-control proving that an in-repository sibling locator is accepted while a resolved repository escape remains rejected.

### 2. Deterministic occurrence identity is checked before governed source validation

`src/aurea_foundry/comparison.py`, `_validate_source_freeze_v2`, computes and validates deterministic `source_ref` before `_load_native_source` performs native schema validation and derivation status-inheritance validation, and before byte/hash and `record_ref`/loaded-native-ID checks.

The governed review order requires source path validation, native schema validation, derivation status inheritance, byte/hash validation, `record_ref`/native-ID validation, and only then deterministic `source_ref` validation before an occurrence can support acceptance. An independent compound witness with both an invalid derivation schema and an arbitrary `source_ref` fails on occurrence identity first, confirming the implemented order.

Minimal correction: reorder the single v2 source-freeze path so deterministic occurrence identity is checked only after the source has passed native schema/status, byte/hash, and native-ID validation, and add a compound order fires-control. No schema or v1 behavior change is required.

## Independent Qwen reconstruction

No builder assertion was used for the census. Direct reconstruction from the two immutable native histories found:

- 36 selected expectation-match measurements in revision 1 and 36 in revision 2;
- 72 unique `(history, measurement)` bindings, 72 exact artifact occurrences, and 72 unique deterministic occurrence refs;
- 36 distinct loaded native `derivation_chain_id` values, each occurring exactly twice;
- 36 same-ID pairs with byte-equal files at different revision-scoped paths, with no occurrence collapse;
- equal 36-item native definition multisets projecting only `case_ref`, `name`, `unit`, and `method`;
- all 72 selected native values are booleans, all false, and values are absent from the definition projection.

Every selected locator is present in its own history provenance and resolves from that history's own revision-scoped path. No comparison manifest, dimension, review, view, class, or result was persisted, and no model was executed.

## Verification

- dedicated v2 suite: 20/20 passed;
- accepted v1 Phase-7 suite: 36/36 passed;
- full Foundry suite: 231/231 passed;
- Core-boundary guard: 4/4 passed;
- independent Draft 2020-12 checks: 3/3 passed;
- candidate `git diff --check`: passed.

Green tests do not override the two decision mismatches above.

## Authority and next gate

The candidate creates no real production comparison package, comparison class, human-review packet or attestation, generated view, aggregate, ranking, standing, admission, trust/arbitration/corroboration weight, AUREA integration, or model/tool egress. The weak anchor role remains unresolved.

**Disposition:** `REJECTED / CORRECTION REQUIRED`.

The next justified gate is one narrow serialized builder correction to the v2 history-relative resolver and v2 source-freeze validation order, with the two missing fires-controls, followed by fresh independent review. V2 remains an implementation candidate; first-production preflight and human-review packet construction remain blocked. This review grants no architectural standing outside that exact disposition.
