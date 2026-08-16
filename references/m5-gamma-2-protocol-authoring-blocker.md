# M5-γ-2 Protocol Authoring Blocker

**Lane:** `EXPERIMENT` (protocol preparation)
**Unit:** `M5-γ-2 — the two protocols`
**Date:** 2026-08-16
**Baseline:** `103febb` (item-1 remedy landed, suite 265 green)
**Result:** `BLOCKED — NEITHER PROTOCOL AUTHORED`

## The blocker

The resumption order requires protocol 1 to declare an execution profile with
**exact-wrapper normalization** — the censused empty-think prefix, byte-exact,
"stripped before token classification". Its bounds state: "No further src change
is authorized by this order beyond the item-1 test remedy."

Those two cannot both hold. Measured at this baseline:

1. **No src implements wrapper stripping in the assessment path.**
   `observed_information_state` classifies the exact response only.
   `calibration.py` holds `EXACT_QWEN_EMPTY_THINK_WRAPPER` and
   `decompose_observed_wrapper`, but those are the accepted post-hoc
   **diagnostic** surface, deliberately separate from the assessor. Ruling 70
   and the Phase-5 closeout leave production normalization unruled.
2. **A declared normalization would be silently ignored.** Executed control:
   adding `assessment.wrapper_normalization` to a valid protocol passes
   `validate_protocol_structure`, and `protocol_assessment_extensions` reads
   back `{subclaim_recording: False, fabrication_trap_assessment: False}`. The
   executor would never perform the declared normalization and would say
   nothing about it.

Authoring protocol 1 as ordered would therefore produce a reviewed, frozen,
hashed document declaring a measurement behaviour the instrument does not
perform — the exact "declared material silently dropped" hazard that M5-γ-2a
built a fail-closed guard against, reintroduced one layer up at the protocol
level.

## Why protocol 2 was not authored either

Protocol 2 (foundation, both extensions off) has no such contradiction and is
implementable today. It was not authored because it must freeze the **new**
execution-source aggregate. Any src change implementing the normalization for
protocol 1 changes that aggregate and invalidates protocol 2 the moment it is
made. Freezing it now would guarantee an immediate re-freeze, and a protocol's
frozen identity is not something to spend twice.

## What is needed

A scoped src authorization to implement protocol-declared exact-wrapper
normalization, with its own review, covering at minimum:

- a declared, validated mode constant so an unknown or unimplemented
  normalization is **refused** rather than ignored;
- stripping strictly limited to the one censused byte-exact prefix, applied
  before token classification only;
- the corrected abstain-not-accuse classifier retained for everything else;
- the profile named, versioned, hashed, and recorded distinct from capability
  identity;
- fires-controls proving a near-miss wrapper is not stripped and that an
  undeclared normalization cannot silently occur.

Once that lands, both protocols can be authored against one stable aggregate.

## Standing

This record creates no measurement, capability conclusion, verdict, or standing.
No protocol was authored, no model executed, no src changed by this unit.
