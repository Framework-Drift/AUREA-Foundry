# M5-γ-2b Normalization Seam Record

**Lane:** `INFRASTRUCTURE` (scoped src authorization)
**Unit:** `M5-γ-2b — THE NORMALIZATION SEAM`
**Date:** 2026-08-16
**Baseline:** `c839c3a`
**Result:** `ACCEPTED (scope-limited) AFTER TWO INDEPENDENT REJECTIONS`

## The defect this unit closes

`references/m5-gamma-2-protocol-authoring-blocker.md` recorded an executed
control: a declared `assessment.wrapper_normalization` key passed
`validate_protocol_structure` and was read back as no extension at all, so the
executor would never perform it and would report nothing. That defect is closed.
An unrecognized value now REFUSES AT LOAD; an absent field means `NONE` and is
recorded as `NONE`.

## The change

- Closed vocabulary `SUPPORTED_WRAPPER_NORMALIZATION_MODES` = `{NONE,
  EXACT_CENSUSED_EMPTY_THINK_PREFIX}`. Unrecognized values refuse at load and in
  the assessor constructor.
- The one normalization strips the forensically censused empty-think prefix,
  byte-exact, that single form only, before token classification only.
- The wrapper bytes have exactly **one** definition, in `calibration.py`.
  Production borrows it through a deferred import, which independent review
  proved necessary (a hoisted copy raises `ImportError: partially initialized
  module` from both entry points), cold-safe, and deadlock-free under a
  16-thread race.
- Primary expectation scoring stays strict on the **un-normalized** response:
  378 CENSUSED-vs-NONE probes produced **0** primary-scoring differences.
- Abstain-not-accuse is retained everywhere else.
- The declared profile is a record fact in three surfaces: each trap result,
  each assessment artifact, and the experiment record's parameters.

## Evidence

- 108/108 durable assessment artifacts byte-identical, with a 96/108 negative
  witness proving the replay would catch a leak into primary scoring.
- 378-probe default-assessor differential byte-identical to a pristine HEAD copy.
- 352 generated trap-result objects, **0** field-level contradictions.
- 8 of 8 fires-controls proven non-vacuous by neutralizing each guard.
- Normalization is unreachable without a validated protocol: 7 assessor
  construction sites AST-enumerated; the only non-default one is digest-gated.
- Suite **275**, all green, no skips. 0 CRLF across 115 declared-LF paths; freeze
  aggregates identical from this tree and a clean LF checkout.

## Review history, unsmoothed

Independent reviewer `/root/m5_gamma_2b_reviewer` rejected twice before
accepting. Round 1: a durable run artifact stated "no normalizer is authorized"
in the same object that recorded the declared mode — the mirror of the defect
this unit closes, landing in the evidence record; and a narrowed phase-5 guard
lost force it did not need to lose, catching only one of four spellings of a
second constant definition. Round 2: the builder reported the guard fixed "in
both places" when only one had been fixed.

Both corrections were reported complete before they were, and both were caught
by direct inspection rather than by reading the builder's report. That is
recorded as the process fact it is.

## Open findings — deferred, not fixed

1. **Derivation chain (open question against the contract's derivation rule).**
   The new deterministic normalization stage is **not represented in the
   derivation chain**. The declared profile is preserved in three record
   surfaces; the chain is the one place it is not. This is an open question
   against `FOUNDRY_BUILD_CONTRACT.md`'s derivation rule, not a style note.
2. **The `assessment` block still has no closed key vocabulary.** A misspelled
   key is silently dropped. This is now the last remaining way a frozen protocol
   can appear to declare the normalization and have it dropped.
3. **LIVE WARNING for the next weak-anchor authoring.** A weak-anchor protocol
   could record a declared mode that its path never applies. Latent, not live
   today — but it is this blocker's own hazard one path over, and it must be
   checked when that protocol is next authored.
4. Disclosure: rewording the `NONE` method strings widened the
   undeclared-normalization delta to 198 of 378 probes by key and method text,
   with **0** outcome, `observed_state`, or primary differences and **0**
   committed bytes affected — all 324 durable assessment artifacts retain the
   historical four-key shape.

## Standing

Measurement machinery only. No measurement, capability conclusion, verdict, or
standing. No contract, corpus, schema, dependency, protocol document, or item-1
surface changed. No model executed.
