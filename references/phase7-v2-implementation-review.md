# Phase 7 comparison representation v2 implementation review

## Current disposition — corrected candidate fresh review

**Result:** ACCEPTED

**Lane:** `SCHEMA_FOUNDATION / INDEPENDENT_REVIEW`

**Reviewer identity:** `/root/phase7_v2_corrected_reviewer`

**Corrected candidate:** `0120487991345cb62b7f3d491f689c3aee25ee12`

**Independently inspected parent:** `97d794ec95cad0071364ab9cfe3bd7fac75af9f8`

**Rejected predecessor:** `f4d348da87be4097762590bd90d5b389b9a159d2`

**Live checkpoints rechecked:** Foundry local and remote `main` at
`96c958793cda8ebab6446a647de006d29b7cfd52`, a later `LICENSE`-only descendant
of the corrected candidate; AUREA local and remote `main` at
`e59d49cf170f7e60c4ca923224a6807494500000`.

### Scope

The corrected candidate has the stated parent and changes exactly:

- `src/aurea_foundry/comparison.py`;
- `tests/test_phase7_comparison_v2.py`;
- `FOUNDRY_STATUS.md`; and
- `FOUNDRY_BUILD_PATH.md`.

It changes no schema, fixture, Qwen evidence, dossier, corpus, dependency, M5
record, AUREA/Core surface, prior review record, comparison package, review
attestation, generated view, class, or result. The candidate tracked tree was
reviewed from clean independent committed bytes. The later live-`main`
`LICENSE` change is outside the candidate and was not touched by this review.

### The two rejected defects are closed

1. **Locator semantics.** The shared resolver preserves the exact native locator,
   starts from the exact canonical history occurrence, joins the locator relative
   to that history artifact's directory, normalizes the joined result, and applies
   canonical repository-path validation to that resolved result. A full-package
   witness preserves `../sibling/derivation.json` from
   `records/revision-1/history.json` and resolves it to exact occurrence
   `records/sibling/derivation.json`. A locator whose normalized resolution is
   `../outside.json` fails as a non-canonical resolved artifact path. Absolute,
   Windows-drive, drive-relative, UNC, and backslash-derived forms remain
   fail-closed. No filename, path-stem, byte, manifest-order, or native-ID
   inference is introduced.
2. **Source-freeze order.** Inspection of the shared v2 source-freeze path and
   compound controls confirms the per-occurrence order is canonical artifact
   path, native parse/schema, derivation status inheritance where applicable,
   exact hash, loaded native identity/`record_ref`, deterministic `source_ref`,
   then indexing. The required compound failures are respectively governed
   schema, status inheritance, byte identity, native identity, and occurrence
   identity when a wrong `source_ref` is paired with each earlier defect or is
   the sole defect. Global source/artifact/native-identity uniqueness checks
   remain structural prechecks and do not replace that per-occurrence order.

### Preserved v1 and v2 behavior

The accepted v1 schemas retain their exact SHA-256 values:

- manifest: `2f5d857b819e0e58cee92ae56ff6a75a801da4b2123e7dcf263c235715303ecf`;
- dimension: `f6e5a740df5d0ea333028b33e978ecc2da1272b26be0b42f5754a1a2291ca829`;
- review: `9508cf22dc33917eea9a08fbbc7fe59471be48a67eb89ab81671f9604e1b955f`.

The accepted 22-file v1 fixture tree remains exactly the same Git tree as at
accepted foundation commit `2496c093d9a24138d8a0813a51cf3d993920c1f5`,
and the v1 suite passes 36/36 through v1 dispatch. All three v2 schemas remain
valid Draft 2020-12 schemas at `2.0.0`.

The fresh regression review confirms the first review's satisfactory findings:
same-ID/same-byte derivations remain distinct source-ref-keyed exact occurrences
without native-ID or byte deduplication; strict evidence is grounded before
definition coverage; coverage is selector-free, multiplicity-preserving, and
non-vacuous; population/denominator remains separate; diagnostics and failures
use exact occurrence semantics; typed human review remains required for semantic
equivalence; cross-version composition fails closed; measurement state remains
separate from epistemic status; and no aggregate, rank, winner, standing,
admission, trust/arbitration/corroboration weight, integration, or egress
authority exists.

### Independent Qwen reconstruction

Direct reconstruction from immutable records, independently of the builder
report and without persisting a package, finds:

- 36 revision-1 plus 36 revision-2 expectation-match measurements;
- 72 unique history/measurement bindings and 72 unique exact source occurrences;
- 36 native derivation IDs, each occurring exactly twice;
- 36 byte-equal revision pairs retained as distinct occurrences; and
- equal 36-item definition multisets projecting exactly native `case_ref`,
  `name`, `unit`, and `method` with multiplicity preserved.

All selected native values are boolean false, but values do not enter the
definition projection. No model was executed and no durable comparison artifact
was created.

### Verification

- dedicated v2 suite: 22/22 passed;
- accepted v1 Phase-7 suite: 36/36 passed;
- full Foundry suite: 233/233 passed;
- Core-boundary guard: 4/4 passed;
- independent Draft 2020-12 checks: 3/3 passed;
- candidate `git diff --check`: passed.

### AUREA freshness and boundary

The full AUREA M4 delta from `86f514875a8e49cbaa282cc990829a9953fbbd82`
through `e59d49cf170f7e60c4ca923224a6807494500000` was independently inspected.
M4 adds and strengthens append-only acquisition recording, replay, declaration
recording and round-trip, high-water persistence for snapshot-store identities,
and torn-append column-zero recovery. Model output remains claim-side ingress
through `ingest_model_assertion` to the injected `process_input` callable. The
model adapter still initiates no request, holds no ledger writer or Core store,
and adds no networking, orchestration, retry, polling, or asynchronous model
path. AUREA-directed model/tool egress remains absent. M4 grants no Foundry
standing, integration authority, or permission to import those mechanisms.

### Authority and next gate

Acceptance is limited to corrected comparison representation v2 implementation.
It does not establish that Qwen is directly comparable, pass production
representation sufficiency, select a comparison class, authorize a real
comparison, or begin human-review packet construction.

The next justified gate is a renewed first-production representation-sufficiency
and comparability preflight over the already selected Qwen population. The weak
anchor remains outside that population, and its future evidence role remains
unresolved.

## Preserved predecessor review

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
