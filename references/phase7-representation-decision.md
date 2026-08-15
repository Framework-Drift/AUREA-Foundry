# Phase 7 durable representation decision

**Status:** ARCHITECT / REVIEWER DECISION — IMPLEMENTED / CORRECTIVE REVIEW REQUIRED

**Lane:** `SCHEMA_FOUNDATION`

**Decision date:** 2026-08-14

**Decision baseline:** Foundry `8708d38685d908c05eecad5af7c847ce572197a9`; AUREA synchronization checkpoint `3158773d1003cb01e994996bb7ab84583be65f29`.

## Decision

Phase 7 selects **Option C** from `references/phase7-comparative-surface-proposal.md`:

> a small source-bound comparison manifest + independent dimension-level typed records + deterministic generated views.

This is a Foundry representation decision only. It is not an AUREA ruling, capability selection, experiment authorization, dossier decision, integration proposal, standing decision, score, ranking, or winner declaration.

## Why Option C

Option A leaves too much load-bearing semantics in prose: missing-state behavior, per-dimension comparability, provenance, and classification checks would be harder to validate and easier to smooth accidentally.

Option B gives stronger closure but puts heterogeneous dimensions into one large comparison record. That creates unnecessary monolithic-schema pressure and makes future convenience fields look more legitimate merely because the record has a place for them.

Option C keeps the durable source package small while allowing each comparison dimension to remain sparse, typed, independently inspectable, and independently comparable. Generated human-readable output remains a derived view rather than a second evidence store.

The choice also fits the current AUREA direction without importing AUREA mechanisms into Foundry: durable records carry source/provenance facts; derived views can be regenerated; authority does not arise from representation convenience.

## Required durable composition

### 1. Comparison manifest

A versioned manifest identifies one comparison package and binds the exact construction inputs. It should carry, at minimum where applicable:

- comparison/package identity and revision;
- comparison question;
- exact capability and dossier references used by the package;
- exact experiment-history references and execution-profile identities used by the package;
- exact source paths/hashes or another deterministic source-freeze representation;
- the ordered set of dimension-record references;
- optional proposed consumer/role context when such context actually exists;
- explicit notes/limitations needed to understand the package boundary.

The manifest must not contain result aggregation, ranking, standing, admission, trust, arbitration, corroboration, collapse-pressure, goal/action authority, consumer selection, or integration authorization.

A proposed consumer or role must never be invented merely to satisfy the schema. If no role-specific comparison question has been selected, the representation must permit that fact honestly rather than manufacturing one.

### 2. Dimension records

Each dimension record is independently typed and source-bound. It should carry, at minimum where applicable:

- dimension identity and revision;
- parent comparison-manifest reference;
- the exact compared populations/profile/history references;
- one comparability classification from the accepted Phase-7 vocabulary:
  - `DIRECTLY_COMPARABLE`
  - `CONTEXTUAL_ONLY`
  - `NOT_COMPARABLE`
  - `NOT_DETERMINABLE_FROM_RECORD`
- the exact requirements checked for that classification;
- structured reasons and confounds;
- exact source references;
- strict measurement material, when the sources support it;
- diagnostic material only as a separate derived assertion with its own provenance/algorithm identity;
- derivation-chain references and inherited epistemic status where applicable;
- failure execution stage and causal attribution as separate axes where failures enter the dimension;
- explicit missing/unavailable states instead of fabricated rectangular data.

Comparability is decided per dimension and population. A capability pair does not receive one global comparability label.

Candidate/model-authored classifications, mappings, or equivalence proposals cannot establish comparability. Where equivalence requires interpretation, that derivation remains explicit and requires independent review; deterministic processing after an interpretive proposal cannot launder it into established equivalence.

### 3. Generated views

Human-readable tables/reports are deterministic generated views over validated durable records.

A generated view:

- must identify its exact manifest/dimension sources;
- must not add a measurement, classification, exclusion, denominator decision, normalization, rank, score, recommendation, or authority not already present in the durable source records;
- must preserve sparse/missing data as sparse/missing rather than filling cells for presentation;
- may be discarded and regenerated without loss of experiment or comparison evidence.

## V1 prohibitions

The initial Phase-7 comparison representation has **no aggregate convenience metric**. This closes the aggregate fork for v1 only; a later separately reviewed revision may revisit it if there is a concrete purpose and anti-standing controls.

V1 must structurally exclude fields or behavior that create or imply:

- overall/composite/weighted score;
- global rank, leaderboard rank, winner, or preferred capability;
- admission or integration authorization;
- `admitted_to_aurea` or exportable standing flags;
- trust, arbitration, or corroboration weights;
- collapse pressure or truth standing;
- goal/action authority;
- automatic consumer or role selection.

No count of weak/adversarial evidence may be transformed into authority merely by aggregation.

## Source and profile rule

The comparison unit remains layered:

`capability identity → execution profile → experiment history → dossier/evidence package → dimension record → generated view`

These layers must remain distinguishable. A measurement obtained from one runtime/template/interface/mode/decoding/scaffolding profile does not automatically become a capability-wide property or transfer to another proposed consumer.

Where proposed role/consumer context exists, it is carried beside the exact execution profile; it is not fused into capability identity.

## What remains unresolved

This decision intentionally does **not** decide:

- whether the weak anchor becomes a formal dossier-backed peer;
- the first production comparative question;
- the next capability to acquire/evaluate;
- any new model execution;
- any Phase-8 AUREA evaluation case;
- any Phase-9 integration proposal;
- any AUREA-directed model/tool egress;
- any Shadow Harness execution or mechanism trial.

Those remain owned by their later passes.

## Authorized implementation pass

The next builder pass is authorized to implement the **representation foundation only**:

- versioned JSON Schema(s) for the comparison manifest and dimension record;
- the minimum deterministic semantic/composition validation needed beyond JSON Schema;
- synthetic valid fixtures and deliberate negative/fires-control witnesses;
- schema/catalog/documentation integration consistent with current Foundry patterns;
- status/build-path synchronization reflecting that Option C is selected and implementation is the current Phase-7 work.

The next pass must **not** create a real comparison package, generated comparative report over live candidates, weak-anchor peer promotion, new dossier, capability selection, acquisition, model execution, Phase-8 case, Phase-9 proposal, or Core integration.

Independent review is required after the builder implementation before any real comparison record is produced.

The authorized representation-foundation implementation now exists as two
versioned Draft 2020-12 schemas, a narrow deterministic composition validator,
and a synthetic four-class fixture package with deliberate fires-controls. This
status update does not review or accept the implementation and does not
authorize a real comparison record or generated view.

Independent review of the first implementation found two blockers: direct
comparability did not require complete accepted-requirement accounting, and
source labels plus deterministic requirement claims were not proven from their
exact bound bytes. The corrective implementation now requires all ten accepted
requirements for `DIRECTLY_COMPARABLE`, explicit `NOT_APPLICABLE` accounting,
source-byte `record_ref` identity, and exact per-member JSON fact equality for
deterministic establishment. These corrections remain review-required and do
not make the implementation independently accepted.

Subsequent review found further production-shape and epistemic-preservation
defects. The earlier `record_ref`-only and caller-supplied `comparison_facts`
implementations, followed by the first fixed-projection implementation, remain
historical implementation steps; they are superseded by the current native
record validation and requirement-specific projection controls. This does not
rewrite or expand the original Option-C decision.

The corrective implementation at `2a668dd985942f9d5a2accb2353c5651d83b084c`
kept native measurement state separate from derivation epistemic status, but it
still treated a chain's unique terminal step as the measurement's exact
epistemic output. Final corrective review identified that as insufficient:
terminal-step uniqueness is a graph fact, not native measurement-to-step
identity. This description is retained as implementation history and is
superseded by the correction below.

Experiment-record v1 binds a measurement to an exact derivation chain but has
no governed measurement step/output reference. Comparison v1 therefore
preserves the exact measurement content, native chain reference, governed chain
source, and the chain's real per-step statuses while assigning the measurement
itself `NOT_DETERMINABLE_FROM_RECORD`. This remains true even when the chain has
one terminal step. The validator does not infer measurement status from graph
shape, measurement names or IDs, method prose, case identity, similarity, or
output naming. A future exact binding requires separately reviewed native
schema evolution; comparison v1 does not invent one.

The accepted Qwen revision-2 case-001 expectation-match and invocation-duration
measurements demonstrate the boundary: both are `MEASURED`, both cite the same
chain, and that chain has one `PREDICTED` terminal assessment, but neither
measurement is thereby `PREDICTED` or `OBSERVED`. The synthetic fixture follows
the same experiment-record v1 rule. Its derivation chains retain genuine
`OBSERVED` deterministic steps independently, without laundering those step
statuses into strict-measurement status. Epistemic uncertainty does not by
itself change comparison eligibility.

Corpus identity now projects only ordered revisioned case references and the
governed corpus aggregate digest. Protocol and execution-source identities are
execution-profile semantics. Attempt scope uses condition, declared attempt
and per-attempt case counts, repeatability attempt count, and seeds; it excludes
repeatability outcomes and free-form reproduction prose. No deterministic v1
projection is advertised for `POPULATION_AND_DENOMINATOR`: when native history
does not establish exact denominator and exclusion semantics, the existing
typed human-review path is required rather than comparison-only experiment
parameters.

`comparison-review.v1` validates a typed declaration of human review ownership,
exact subject, reviewed sources, derivation, and bounded disposition. It is not
cryptographic identity proof. A real attestation must be supplied and accepted
through the human-review gate; it must never be synthesized from candidate
output merely to satisfy schema or validation. Signing and PKI remain outside
this pass.
