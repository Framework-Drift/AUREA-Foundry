# Phase 7 comparative surface proposal

**Status: PROPOSAL / INDEPENDENT REVIEW PENDING**

**Lane:** `SCHEMA_FOUNDATION`

This document proposes requirements for a future AUREA Foundry comparative
surface. It is not a ruling, schema, comparison record, engine, leaderboard,
capability selection, admission decision, or integration proposal. Measurements
remain experiment-history facts and grant no AUREA standing.

## Grounding inspected for this proposal

The proposal is grounded in the current governed Foundry contract and these
accepted durable evidence classes:

- capability dossier `DOS-QWEN3-4B-GGUF-Q4-K-M-001` and its deterministic
  dossier-construction source freeze;
- `EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@1`;
- `EXP-QWEN3-4B-FOUNDATION-TEMPZERO-001@1`;
- `EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@2`;
- `EXP-QWEN3-4B-FOUNDATION-TEMPZERO-001@2`;
- accepted Qwen3-4B strict-history and exact-wrapper diagnostic evidence;
- weak-anchor capability, experiment, calibration, and v2 contrast evidence;
- capability-dossier schema v2 and the Foundry standing boundary.

The existing weak-anchor/4B calibration contrast is evidence about its frozen
population. It does not already define the general Phase-7 architecture.

## Proposed comparison unit

Phase 7 should keep five levels distinct and carry their identifiers separately.

1. **Capability identity** identifies the durable candidate model, tool, solver,
   runtime, dataset, or other evaluated capability. It does not inherit every
   observation made under one profile as an unconditional property.
2. **Execution profile** identifies the runtime and build, model artifact,
   prompt/template/interface, reasoning mode, decoding and sampling settings,
   seed, context and output limits, hardware, environment, and scaffolding under
   which a measurement was obtained.
3. **Experiment history** identifies one immutable experiment revision and its
   actual observations, procedure state, failures, missing evidence,
   derivations, and repeatability scope. A revision never overwrites or absorbs
   another revision.
4. **Capability dossier** packages accepted evidence for one capability without
   granting standing or flattening profile-specific measurements.
5. **Comparative view** is a derived, source-bound presentation over compatible
   dossier and/or history evidence. It does not rewrite any source record.

Every comparative assertion should name the level at which it applies. A
procedure failure remains a procedure failure, not candidate performance. A
diagnostic transformation remains a derived diagnostic, not corrected strict
history. A profile-bound result remains profile-bound.

## Proposed direct-comparability requirements

Two measurements should enter a direct comparison only when the comparison
record can establish all applicable requirements:

- identical or explicitly equivalent corpus and case revisions;
- identical expected-outcome definitions for the compared dimension;
- the same evaluated population and denominator, with exclusions named;
- compatible candidate-visible interface contracts;
- compatible scoring and assessment rules;
- compatible execution-condition and profile semantics;
- compatible attempt populations and repeatability scope;
- the same measurement definition and compatible units;
- equivalent treatment of failures, abstentions, and unavailable evidence;
- enough exact provenance to reconstruct both sides.

“Same benchmark name” is insufficient. Equivalence must be sourced or reviewed;
it must never be inferred merely to make a table rectangular. Failure of any
requirement should produce an explicit non-direct state with reasons and
confounds rather than a forced numeric comparison.

## Proposed comparison classes

- **DIRECTLY_COMPARABLE** — every requirement relevant to the dimension is
  established, and the exact compatible populations can be compared.
- **CONTEXTUAL_ONLY** — evidence can be shown together to illuminate a question,
  but one or more material differences prohibit a direct quantitative claim.
- **NOT_COMPARABLE** — the populations, meanings, or measurement definitions do
  not support the proposed comparison.
- **NOT_DETERMINABLE_FROM_RECORD** — the durable sources do not establish enough
  information to classify or populate the dimension.

Each classification should carry structured reasons, exact source references,
and confounds. Classification applies per dimension and population, never once
to an entire capability pair.

### Comparability-classification authority

Comparison classes are Foundry assessments over exact durable source evidence;
they are not candidate-authored facts. A learned or generative candidate may
propose classifications, reasons, mappings, or equivalence claims, but such a
proposal cannot establish eligibility, change a denominator, declare two
populations equivalent, authorize an aggregate, or create standing.

Where identities and definitions admit exact checks, deterministic verification
is preferred. Where equivalence requires interpretation, the interpretive or
generative derivation must remain explicit and source-bound and must receive
independent review. Deterministic processing downstream of an interpretive
proposal cannot launder that proposal into established equivalence.

## Source-grounded examples

These examples motivate the requirements; their classifications remain part of
this review-pending proposal.

### Qwen3-4B primary revision 1 versus primary revision 2

Both accepted histories are completed `PRIMARY_NON_THINKING` conditions over
the same 18 accepted seed cases and two attempts, use the frozen strict
assessor, record 36 strict observations with 0 matches, and establish
condition-local identical repeatability. The v1.5 history states that its only
experiment-semantic correction is the pre-execution path-budget guard while the
model, runtime, corpus, interface, sampling, and assessor remain unchanged.

Those facts make matched strict case outcomes a candidate for
`DIRECTLY_COMPARABLE` after a future comparison verifier confirms the exact
population and profile identities. This does not make the revisions identical:
their protocol and execution-source identities remain distinct and must be
shown. Latency or resource comparison must additionally retain run/environment
conditions and measurement definitions.

### Qwen3-4B versus the weak anchor

The accepted v2 calibration contrast contains matching 36-observation seed
surfaces, but it also records different model sizes and quantizations:
Qwen3-4B `Q4_K_M` versus Qwen3-0.6B `Q8_0`. Execution-profile identities differ,
and the weak anchor currently has accepted acquisition, experiment, and
calibration evidence but no accepted capability dossier.

The existing seed contrast therefore supports `CONTEXTUAL_ONLY` treatment in a
general Phase-7 surface unless a later review establishes narrower direct
comparability. Observed differences cannot be attributed solely to parameter
count or solely to quantization. It is not presently a dossier-to-dossier peer
comparison.

### TEMPZERO revision 1

`EXP-QWEN3-4B-FOUNDATION-TEMPZERO-001@1` is an accepted failed procedure with
zero completed case histories, one `FAILED_EXECUTOR` procedure failure, no
candidate derivation, and no repeatability claim. Candidate-quality dimensions
are therefore `NOT_DETERMINABLE_FROM_RECORD`; uninvoked cases are not candidate
failures and zero completed cases is not a zero score.

### Weak-only metamorphic evidence

The accepted contrast records 8 unchanged-relation and 10 transition-relation
weak observations and explicitly states that no direct Qwen3-4B counterpart was
executed. A weak-versus-4B metamorphic robustness claim is `NOT_COMPARABLE` for
that population. The absence of a counterpart must not be filled from seed-case
results.

## Proposed multidimensional surface

A future representation should support dimension records independently. A
capability need not populate every dimension.

- strict task and interface success/failure by exact case population;
- diagnostic-only equivalence, separately labeled and sourced;
- abstention and withholding behavior;
- appropriate `ABSENT`, `UNKNOWN`, `AMBIGUOUS`, and
  `NOT_DETERMINABLE_FROM_RECORD` behavior;
- fabrication or unsupported-value behavior;
- procedure failures separated from candidate failures;
- repeatability scoped to exact experiment revision and condition;
- invocation, startup, and procedure latency with definitions and units;
- RAM and process-memory observations;
- VRAM only where actually measurable, otherwise explicit missing state;
- disagreement patterns over compatible case identities;
- metamorphic behavior only over compatible base/transform/relation identities;
- task- and category-specific strengths and weaknesses;
- unresolved limitations, profile differences, and confounds.

Rows or panels should remain sparse when evidence is absent. Missing evidence is
not zero, failure, abstention, or poor performance.

## Strict and diagnostic evidence

Strict experiment results are immutable. A diagnostic may be displayed beside
them only as a separate derivation carrying exact algorithm identity, exact
source population, derivation and provenance status, and inherited epistemic
status where applicable. A diagnostic derivation never acquires standing and
cannot convert a measurement into truth, trust, authority, admission, or
architectural standing. Diagnostic equivalence cannot become strict success,
cannot authorize production normalization, and cannot remove inherited
generative or uncertain provenance.

For the completed Qwen3-4B histories, the frozen strict result remains 0/36 for
each condition/revision. The exact-wrapper diagnostic is contextual post-hoc
evidence; it does not rewrite those values or represent what the model
“actually said.”

## Failure taxonomy requirement

A future comparative view should represent execution stage and causal
attribution as separate axes. Stage may identify preflight, startup, invocation,
transport, HTTP, extraction, truncation, storage, executor, assessment, or
finalization. Attribution may identify candidate, procedure, instrument,
environment, or `NOT_DETERMINABLE_FROM_RECORD`.

An execution stage does not establish its cause. Invocation, transport, HTTP,
extraction, truncation, storage, executor, and similar failures are not
automatically candidate-attributable merely because an invocation was attempted.
Candidate attribution requires durable evidence establishing that cause;
procedure, instrument, and environment failures remain separate. When the
durable record cannot establish causation, attribution must remain explicitly
unavailable rather than inferred.

A future comparative view should still distinguish candidate output assessed
against an expectation, candidate abstention or withholding, and failures for
which candidate causation is durably established. Only compatible classes may
share a denominator. Infrastructure or procedure failures do not enter a
candidate-performance denominator merely because a candidate invocation was
attempted, and their counts must be shown separately. The revision-1
temperature-zero procedure remains procedure failure without candidate
performance evidence.

## Weak-anchor asymmetry: unresolved alternatives

The current evidence topology is asymmetric: Qwen3-4B has an independently
accepted dossier; the weak anchor does not. Independent review must choose among
at least these alternatives before a formal peer comparison:

1. retain the weak anchor as calibration-context-only evidence;
2. create and independently accept a weak-anchor dossier before treating it as
   a formal dossier-backed peer;
3. permit explicitly labeled evidence-level contextual contrasts without
   calling them dossier-to-dossier comparisons.

This proposal does not choose an alternative and does not authorize a
weak-anchor dossier.

## Proposed source and provenance requirements

A future comparison should preserve:

- capability and dossier identifiers and revisions;
- exact experiment IDs and revisions;
- execution-profile identity and material profile fields;
- exact corpus, case, transformation, and population identities;
- source paths and SHA-256 identities where applicable;
- derivation-chain references and inherited epistemic status;
- exact diagnostic/transformation algorithm identity and parameters;
- explicit unavailable-evidence states with reasons;
- structured confound annotations;
- the comparison-class decision and the requirements checked for it.

A deterministic comparison-construction source freeze may bind the exact files
used to construct a comparison. It should remain distinct from deeper
referenced evidence lineage and need not duplicate the transitive evidence tree.

## Presentation versus durable-record fork

Independent review must choose a representation before implementation.

### A. Generated human-readable report only

This is flexible for heterogeneous evidence and inexpensive to evolve, but
machine validation, stable missing-state semantics, and reproducible
classification checks are weaker. Prose can accidentally imply ranking.

### B. Machine-validatable comparison record plus generated report

This offers stronger closure, provenance, reproducibility, and fires-controls,
but risks premature schema rigidity across heterogeneous capability classes. A
schema can also make an aggregate or standing field look legitimate merely
because a slot exists.

### C. Another representation

Examples include a small source-bound comparison manifest plus dimension-level
typed records, or versioned profiles with generated views. This could reduce
monolithic-schema pressure but introduces composition and validation rules that
must be designed explicitly.

No option is selected here.

## No score, ranking, or standing

Multidimensional comparison does not imply total ordering. This proposal
defines no composite score, weighted score, trust score, arbitration or
corroboration score, quality rank, leaderboard rank, winner, admission
threshold, or automatic recommendation.

Whether a convenience aggregate can ever be presented without laundering
heterogeneous evidence into standing is an **UNRESOLVED ARCHITECTURAL FORK**.
Any later proposal would need explicit purpose, dimension compatibility,
missingness and denominator rules, sensitivity analysis, anti-standing
controls, and independent review. It is not solved by this proposal.

A comparative surface must not produce or modify `admitted_to_aurea`,
`score_exportable_to_arbitration`, `trust_weight_exportable`, or
`corroboration_weight_exportable`. It must not generate collapse pressure,
evidence standing, trust, weights, goal/action authority, admission, consumer
selection, or integration authorization.

## Later candidate-selection evidence requirements

No next capability is selected. A later reviewer-led selection should begin
with a useful comparative question and document:

- which dimension or uncertainty the candidate can illuminate;
- why existing evidence cannot answer that question;
- artifact/runtime identity and licensing feasibility;
- hardware and operational feasibility;
- expected corpus/profile compatibility or the reason for intentional
  heterogeneity;
- what direct, contextual, or non-comparable outcome would still be useful;
- how selection avoids result-dependent tuning and fashion/size/novelty bias.

Possible question classes include execution-profile sensitivity, capability
class differences, abstention/fabrication behavior, deterministic-versus-
generative tradeoffs, or resource-quality tradeoffs. They are proposals, not
acquisition authorization.

## Review gates and unresolved forks

Independent review remains required for:

- the comparison-class vocabulary and per-dimension eligibility rules;
- representation option A, B, C, or another design;
- whether and how a weak anchor may become a formal peer;
- whether any aggregate convenience metric is permissible;
- the first comparative question and next capability selection;
- future source-freeze and semantic-validation mechanics;
- any later schema, engine, report, dossier, acquisition, or execution pass.

Until those decisions are reviewed, this proposal grants no implementation,
execution, Phase-8, Phase-9, AUREA standing, or integration authority.
