# Phase 7 Successor Representation Decision

**Lane:** `COMPARISON_DESIGN`

**Decision:** `COMPARISON REPRESENTATION V2 SELECTED / DERIVATION LOCATOR-vs-IDENTITY CORRECTION RECORDED / IMPLEMENTATION NEXT`

**Decision date:** 2026-08-15

**Original decision starting HEAD:** `cf3d8785caea0f54f954e06dd6d864b58075f11c`

**Correction starting HEAD:** `81928d26dab51a53acc37605a8fdb2fa3b02e68a`

**Live AUREA checkpoint:** `86f514875a8e49cbaa282cc990829a9953fbbd82`

## Authority and scope

This architect/reviewer decision selects the governed representation contract for
the next Phase-7 implementation pass. It does not implement a schema, validator,
fixture, test, comparison record, review attestation, generated view, or real
comparison.

The accepted Option-C v1 foundation remains accepted historical evidence. Its
schemas, behavior, fixtures, tests, acceptance, and interpretation are not
mutated, revoked, or retroactively corrected. The successor is a separately
versioned representation, not an in-place change to v1.

## Measured decision basis

The first-production decision selected the exact-interface comparison question
and the Qwen3-4B `PRIMARY_NON_THINKING` revision-1/revision-2 population. The
subsequent read-only preflight froze and inspected the intended production source
surface without constructing a comparison. It found:

- 72 intended strict evidence bindings, comprising 36 measurements from each
  exact native history;
- 72 required history-relative derivation files;
- 36 native `derivation_chain_id` values repeated once across the two history
  locations, with each repeated pair byte-identical but both exact occurrences
  required for provenance;
- 36/36 pairwise-equal native measurement definitions across ten exact method
  tuples; and
- a v1 establishment path that can inspect one caller-selected measurement per
  member without proving coverage of every strict evidence item.

Accepted v1 cannot freeze both exact derivation occurrences because construction
`record_ref` and `artifact_ref` are each globally unique while native derivation
identity is only `derivation_chain_id`. Byte equality cannot substitute for exact
source occurrence. Human review also cannot repair either mechanical defect. See
`references/phase7-first-production-comparison-preflight.md` for the measured
preflight record.

## Decision

The selected successor is **COMPARISON REPRESENTATION V2**. A future
implementation must version all three representation schemas:

- comparison manifest v2;
- comparison dimension record v2; and
- comparison review v2.

No v2 schema file is created by this decision pass.

V2 preserves Option C: a small source-bound manifest, independent typed dimension
records, and separately authorized deterministic generated views later. It
changes source-reference semantics and deterministic measurement-definition
coverage, so it cannot be represented as a compatible extension of the v1 schema
identifiers.

## Native record identity and exact source occurrence

Every v2 manifest construction source must carry these fields:

| Field | Meaning |
| --- | --- |
| `source_kind` | Governed native record kind. |
| `source_ref` | Globally unique identity of this exact construction-source occurrence. |
| `record_ref` | Identity resolved from the validated native record content. |
| `artifact_ref` | Normalized exact repository-relative path of this occurrence. |
| `sha256` | SHA-256 of the exact artifact bytes at `artifact_ref`. |

The validator must enforce all of the following:

1. `source_ref` is globally unique across the manifest.
2. `artifact_ref` is globally unique across the manifest.
3. `record_ref` is globally unique except that repeated `record_ref` values are
   permitted only for `DERIVATION_CHAIN` construction sources. A repeated value
   cannot mix derivation and non-derivation source kinds.
4. Native schema validation and native identity resolution occur before a
   construction source is admitted.
5. Exact byte identity is checked independently for every occurrence. Equal bytes
   at different paths remain different source occurrences.

`source_ref` is deterministic:

- for every non-derivation construction source, `source_ref == record_ref`;
- for a derivation construction source,
  `source_ref == "DERIVATION_SOURCE:" + artifact_ref`, where `artifact_ref` is
  the normalized exact repository-relative path.

Derivation `source_ref` values must not use truncation, randomness, a
builder-chosen alias, native-identity suffixing, or byte-based deduplication. A
move to a different governed path creates a different exact source occurrence and
therefore a different deterministic `source_ref`, even when native identity and
bytes are unchanged.

## Three distinct derivation facts

V2 must keep the following typed facts separate.

### A. Native derivation reference / locator

This is the exact string carried by the native experiment record, such as:

`derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-001-R1-A1.json`

It is a history-relative artifact locator. It is not assumed to equal a
`derivation_chain_id`.

### B. Native derivation record identity

This is the validated derivation record's own `derivation_chain_id`. The v2
construction source records that independently loaded identity as `record_ref`.

### C. Exact derivation source occurrence

This is the exact governed artifact occurrence selected by the comparison
package. Its identity is:

`source_ref = DERIVATION_SOURCE:<normalized repository-relative artifact_ref>`

All three facts remain distinct. V2 must not derive one from another except where
the governed source explicitly defines the relation.

### Exact production witness

The same selected expectation-match measurement supplies an auditable witness in
both immutable histories.

- Revision 1:
  - history: `EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@1`;
  - measurement: `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-001-R1-A1-EXPECTATION_MATCH`;
  - native locator: `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-001-R1-A1.json`;
  - resolved `artifact_ref`: `experiments/qwen3-4b-pilot-v1/records/EXP-QWEN3-4B-FOUNDATION-PRIMARY-001/revision-1/derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-001-R1-A1.json`;
  - loaded native `derivation_chain_id` and required future v2 source-entry
    `record_ref`:
    `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-001-R1-A1`;
  - exact SHA-256: `1f216337f561a63bb5a557575cc3a50c42cd9fded94256ea6bc24285c7849afd`;
  - required future v2 exact occurrence `source_ref`:
    `DERIVATION_SOURCE:experiments/qwen3-4b-pilot-v1/records/EXP-QWEN3-4B-FOUNDATION-PRIMARY-001/revision-1/derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-001-R1-A1.json`.
- Revision 2:
  - history: `EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@2`;
  - measurement: `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-001-R1-A1-EXPECTATION_MATCH`;
  - native locator: `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-001-R1-A1.json`;
  - resolved `artifact_ref`: `experiments/qwen3-4b-pilot-v1/records/EXP-QWEN3-4B-FOUNDATION-PRIMARY-001/revision-2/derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-001-R1-A1.json`;
  - loaded native `derivation_chain_id` and required future v2 source-entry
    `record_ref`:
    `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-001-R1-A1`;
  - exact SHA-256: `1f216337f561a63bb5a557575cc3a50c42cd9fded94256ea6bc24285c7849afd`;
  - required future v2 exact occurrence `source_ref`:
    `DERIVATION_SOURCE:experiments/qwen3-4b-pilot-v1/records/EXP-QWEN3-4B-FOUNDATION-PRIMARY-001/revision-2/derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-001-R1-A1.json`.

The locator and native record identity are different strings in both witnesses.
Equal native identity and bytes do not collapse the two exact occurrences.

## History-relative derivation resolution

V2 must preserve the native derivation reference/locator carried by an experiment
history, the exact governed construction-source occurrence selected from that
locator, and the loaded occurrence's independent native record identity.

For an exact native history source occurrence and one native derivation
reference/locator, the validator must:

1. take the exact native derivation reference string from the experiment record;
2. where the reference comes from a measurement or failure, verify that exact
   locator is also permitted or present in the history's governed provenance
   surface as required by the native history semantics;
3. start from the exact history source occurrence's `artifact_ref`;
4. resolve the native locator relative to the history artifact's directory;
5. normalize and validate the resulting repository-relative path under the v2
   path rules;
6. require exactly one `DERIVATION_CHAIN` construction-source occurrence whose
   `artifact_ref` is that exact path;
7. load that exact occurrence and validate its governed derivation-chain schema,
   derivation status inheritance, exact byte hash, source-entry `record_ref`
   equality with the loaded document's actual `derivation_chain_id`, and
   `source_ref` equality with
   `DERIVATION_SOURCE:<normalized exact artifact_ref>`; and
8. return and bind that exact `source_ref`.

The validator must not require `source.record_ref == native_derivation_reference`.
The former is a native record identity and the latter is a relative artifact
locator. It must not derive an expected `derivation_chain_id` from a filename,
path stem, string stripping, regular expression, byte equality, or another
revision's ID. No filename convention becomes governed identity merely because
the current corpus follows it, and v2 asserts no generic
path-name-to-`derivation_chain_id` equivalence.

Resolution must not select a source by native derivation identity alone, by byte
identity, or by first match. Thus the same 36 native derivation identities may be
preserved across 72 exact revision-scoped source occurrences without conflating
their provenance.

Strict evidence, diagnostics, failures, deterministic requirement checks, and
human-review derivations that cite governed chains must use exact v2 source
occurrence references wherever source-reference semantics apply. Native record
references remain separately preserved where the native record itself supplies
them.

## Strict-evidence derivation binding

The native experiment's exact derivation reference/locator must be preserved
unchanged in the strict evidence's native epistemic binding. If the future v2
schema retains the existing field name `native_derivation_chain_ref`, that field
must contain the exact native experiment-record reference string and must not be
interpreted as a `derivation_chain_id`.

Exact comparison provenance separately binds:

`derivation_source_ref = <the v2 source occurrence resolved from that locator>`

The selected construction source separately carries:

`record_ref = <the loaded derivation document's actual derivation_chain_id>`

The preserved relation is therefore:

`native locator → exact source occurrence → native derivation record identity`

None of those three typed facts may be collapsed into another.

## Comparison review v2

Comparison review must be versioned to v2 because `reviewed_source_refs` and
`derivation_chain_refs` participate in the changed exact-source-reference
semantics. The v2 review must bind exact source occurrences under the same
history-relative derivation rule.

The accepted human boundary does not change. The reviewer remains explicitly
`HUMAN`, independent of the candidate, bound to one exact comparison,
dimension, revision, and requirement, and limited to `ESTABLISHED` or
`NOT_APPLICABLE` for that exact subject. The review remains an attestation rather
than cryptographic identity proof and grants no score, rank, standing, admission,
integration, or architectural authority.

## Complete strict-evidence measurement-definition coverage

V2 removes `NATIVE_MEASUREMENT_DEFINITION_EQUALITY` as an establishment path in
the v2 dimension schema and validator. It remains part of immutable v1 behavior.

The v2 method is:

`STRICT_EVIDENCE_MEASUREMENT_DEFINITION_COVERAGE_EQUALITY`

This method is valid only for
`MEASUREMENT_DEFINITION_AND_UNITS`. Its evidence bindings may identify only:

- one population `member_ref`; and
- that member's exact native experiment-history `source_ref`.

Bindings must not accept a caller-selected `measurement_id`, measurement subset,
JSON pointer, case selector, or projection selector. Every population member must
be bound exactly once to its own exact native history.

The validator must derive the full selected population from
`dimension.strict_evidence`. Before projection, every strict evidence item must
pass its complete native-content, native-measurement, member/history, source, and
derivation validation. The coverage method must not make an invalid evidence item
valid.

Every bound population member must contribute at least one fully validated strict
evidence item to the projection. An empty per-member evidence population must not
establish `MEASUREMENT_DEFINITION_AND_UNITS` by vacuous equality. This
non-vacuity rule does not decide whether the selected evidence population is
complete; `POPULATION_AND_DENOMINATOR` remains independently responsible for
that question.

For each population member, the validator then constructs a canonical multiset
containing one entry for every selected strict evidence item belonging to that
member. Each entry contains exactly:

- native `case_ref`, preserving `null` as `null` rather than dropping it;
- native measurement `name`;
- native measurement `unit`; and
- native measurement `method`.

Multiplicity is preserved. The validator must require the complete canonical
multisets to be equal across members. It must not project measurement values,
outcomes, observation state, availability or epistemic status, reasons,
rationales, repeatability outcomes, scores, or other result-dependent material.

This method proves only that the definitions of all strict evidence actually
admitted to the dimension are equivalent across members. It does not prove that
the selected strict evidence is the complete intended case, attempt, or
measurement population. Population membership, denominator, exclusions, and
completeness remain the separate responsibility of
`POPULATION_AND_DENOMINATOR`. Equal definition multisets must not establish that
separate requirement.

## Reconstructable provenance in v2

V2 retains the conceptual deterministic method
`INDEPENDENT_NATIVE_PROVENANCE_SUFFICIENCY` for
`RECONSTRUCTABLE_PROVENANCE`, but all governed derivation bindings use exact
source occurrences.

For each bound member history, the validator must enumerate its ordered native
derivation reference/locator population, resolve each locator by exact
history-relative path, bind each locator to exactly one v2 derivation source
occurrence, validate each occurrence's independent native record identity, and
preserve the ordered locator-to-occurrence mapping. Members are not required to
have equal locators, equal native derivation IDs, or equal occurrence references;
this is independent provenance sufficiency, not provenance identity equality.

This method must support the measured Qwen production shape of 36 locations from
revision 1 plus 36 locations from revision 2 even though those 72 occurrences
contain only 36 distinct native derivation identities.

## Version dispatch and compatibility

The future implementation must support accepted v1 unchanged through explicit
schema-version dispatch. It may use common helpers for native validation, byte
freezing, canonical paths, and other genuinely shared mechanics, but v1 records
must continue through v1 schema and semantic rules while v2 records continue
through v2 rules.

There must not be a second independent comparison engine whose behavior can drift
from the first. One governed comparison entry point must dispatch to explicit
version-specific schema and semantic validation. Cross-version composition is not
authorized unless a later decision specifies and reviews it.

## Required future fires-controls

The v2 implementation is not reviewable without deliberate controls proving at
least the following.

### Exact source-occurrence controls

- Two exact derivation paths with the same validated `record_ref` and identical
  bytes are both retained with distinct deterministic `source_ref` values.
- Repeated `record_ref` is rejected for every non-derivation kind and when a
  repeated value mixes source kinds.
- Duplicate `source_ref` or duplicate `artifact_ref` is rejected.
- A derivation `source_ref` that differs from
  `DERIVATION_SOURCE:<normalized artifact_ref>` is rejected.
- Absolute, escaping, or non-normalized artifact paths are rejected before source
  identity is accepted.
- A source-entry `record_ref` that differs from the loaded derivation document's
  actual `derivation_chain_id` is rejected.
- An expected history-relative artifact path that resolves to no
  `DERIVATION_CHAIN` source occurrence or to more than one occurrence is
  rejected.
- An occurrence at the expected path with the wrong `source_kind`, failing the
  governed derivation schema, or failing status-inheritance validation is
  rejected.
- An occurrence at the expected path with changed bytes or a wrong frozen hash is
  rejected.
- An arbitrary `source_ref` is rejected.
- Native-identity-only lookup and byte equality are each forced not to substitute
  for the exact history-relative path; manifest order cannot select an ambiguous
  occurrence.
- No generic path-name-to-`derivation_chain_id` equivalence is asserted or tested
  as a v2 rule.
- V1 fixtures and accepted v1 behavior continue to pass through v1 dispatch
  without acquiring v2 source semantics.

### Measurement-definition coverage controls

- The complete 72-item production-shaped strict surface yields equal full
  per-member definition multisets when all native definitions match.
- A definition mutation in a non-representative strict item—outside any former
  one-per-member selector—causes coverage equality to fail.
- Missing, extra, or duplicate strict evidence for only one member causes the
  multiset comparison to fail; multiplicity cannot collapse to set membership.
- `case_ref: null` remains part of the canonical entry and cannot be silently
  omitted or coerced.
- The method rejects any caller-supplied measurement identifier or projection
  selector.
- Changing only a measurement value, outcome, observation state, epistemic
  status, reason, or rationale does not enter the eligibility projection.
- Removing the same paired strict items from every member may leave definition
  coverage equal but does not establish `POPULATION_AND_DENOMINATOR`, proving the
  two responsibilities remain separate.
- Every projected item first passes the existing strict native-grounding and
  exact-source rules; coverage cannot launder invalid evidence.
- Zero selected strict evidence for every member does not establish
  `MEASUREMENT_DEFINITION_AND_UNITS`.

### Read-only production witness

The implementation pass must include a read-only Qwen witness that resolves all
72 required derivation occurrences and all 72 intended native strict
measurements from the two immutable selected histories, confirms the 36 repeated
native identities remain 72 exact sources, and exercises the complete
measurement-definition projection. The witness must create no comparison record,
review attestation, generated view, result, class, or durable evidence and must
not execute a model.

## Unchanged governance boundaries

V2 does not alter:

- the four per-dimension comparison classes;
- the ten requirements for `DIRECTLY_COMPARABLE`;
- result-independent eligibility;
- typed human ownership where semantic equivalence requires interpretation;
- measurement state being separate from epistemic status;
- experiment-record-v1 measurement epistemic status remaining
  `NOT_DETERMINABLE_FROM_RECORD` absent native measurement-to-step/output
  identity;
- strict evidence being separate from diagnostics;
- exact strict-measurement, unavailable-strict-evidence, and failure grounding;
- execution stage being separate from causal attribution;
- derivation-chain status-inheritance enforcement;
- capability, execution-profile, experiment-history, dossier, comparison, and
  generated-view layer separation; or
- the prohibition on aggregate score, rank, winner, standing, admission, trust,
  arbitration or corroboration weight, integration authority, consumer
  selection, or AUREA-directed model/tool egress.

This decision selects no comparison class and authorizes no package, human-review
packet, attestation, generated view, aggregate, standing, admission, or
integration action.

## Weak anchor and deferred work

The weak anchor remains outside the selected first production population. V2
source occurrences and measurement-definition coverage do not solve its
27-case-versus-18-case subset-population issue, and this decision does not select
its future evidence role. The three unresolved roles remain:

1. calibration-context only;
2. independently accepted dossier-backed peer; or
3. explicitly labeled evidence-level contextual contrast without calling it
   dossier-to-dossier.

That choice must not be made for implementation convenience.

Generated-view implementation, any post-v1 aggregate proposal, next-capability
selection/acquisition/execution, Phase 8, Phase 9, AUREA-directed model/tool
egress, and the Shadow Harness remain unresolved and unauthorized.

## Next justified gate

The next justified gate is implementation and independent review of comparison
representation v2 against this decision, including the required fires-controls
and read-only production witness. Only after that implementation is independently
accepted may the selected Qwen population repeat representation-sufficiency and
comparability preflight. Human-review packet construction remains blocked until
the rerun establishes that the representation is sufficient.

No real comparison is authorized by this decision.
