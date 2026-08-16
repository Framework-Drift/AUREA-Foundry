# M5-GAMMA-2C REVIEW -- ASSESSMENT-BLOCK CLOSED KEY VOCABULARY

**Subject**: commit `b1a96a1164b701529258b2f54d36150639d4e0b3` (parent `a79fba54a08959bb5a1aab13d66a3611ca6b0893`)
**Review pass**: 2026-08-16, performed under CROSS_REPO_PROTOCOL v1.0.0 section 4 -- a separate pass taken fresh from the committed tree, not a separate party. What was independently re-derived is listed; what rests on the build pass's authoritative run is stated.
**Verdict**: **ACCEPTED.**

## Independently re-derived by this review

1. **Byte identity of the committed surfaces.** Both changed files were re-copied from the committed tree and byte-compared against the exact copies the drafting lane's executed container verification ran on: identical. Every executed result therefore transfers to `b1a96a1`. CRLF 0 in both files, re-counted.
2. **The guard, by AST, not by report.** `ASSESSMENT_BLOCK_KEYS` has exactly seven members (`case_assessors`, `declared_limitation`, `fabrication_trap_assessment`, `judge`, `non_present_contract`, `subclaim_recording`, `wrapper_normalization`). Inside `validate_protocol_structure` the unknown-key refusal sits at line 304, immediately after the block read at 303 and before the first value check at 310 -- an unknown key refuses before any value is interpreted.
3. **The ten controls re-executed** against the byte-identical committed code: 10/10 green. The non-vacuity control is real -- the same document refuses with the unknown key present and validates with only that key removed, so the refusal is attributable to the key and to nothing else.
4. **The sweep the build pass deferred, re-run in full.** Every `["assessment"][...]` write and every `"assessment": {` construction across all fourteen src and test files was enumerated. Findings: every write into a *protocol* assessment block is a vocabulary member (gamma-2a's bad-VALUE controls on known keys; gamma-2b's `wrapper_normalization` writes) or a deliberate gamma-2c refusal control inside `assertRaises`. The `calibration.py` assessment dicts (lines 683, 769-826, 1315) are result artifacts that `validate_protocol_structure` never sees. The one from-scratch dict carrying `protocol_version` (calibration.py:203) is a hash-pinned manifest *reference* structure, not a loadable protocol document. All protocol loads route through `load_frozen_protocol`, which calls the guarded validator. **No standing surface can be broken by the guard, and no path exists that loads a protocol around it** -- confirmed across `calibration.py` (five load sites) and `pilot_executor.py` (one load site).

## Resting on the build pass's authoritative run (not re-derived here)

The full Windows suite: 285 green, 0 skips, with the era-honesty surfaces confirmed as targeted runs (gamma-2a/2b module 40 OK including 108/108 durable byte-identity and the 378-probe differential; weak-anchor and item-1 surfaces 30 OK). This review's container cannot execute that suite; the build pass's run at the committed tree is the operative evidence and is consistent with everything re-derived above.

## Bounds check

Scope is exactly two files: one src file (+24, two hunks -- the constant and the guard), one new test file (+164). No contract, corpus, schema, dependency, or protocol-document change. No model execution. Gamma-2b behavior untouched -- the value vocabulary, the normalization, and abstain-not-accuse are unreached by the diff. Item-1 and weak-anchor surfaces untouched.

## Findings routed to the manifest

1. The handoff's run command (`pytest`) was wrong for this unittest-based repository -- a defect in the delivered order, charged to the drafting lane by the ruling that accompanies this review (the twenty-first drafting-lane finding).
2. No pass-lane finding. The build pass's two disclosures were both correct and both material; the disclosure discipline worked.

## What gamma-2c closes, on the record

With gamma-2b's value vocabulary and gamma-2c's key vocabulary, a frozen protocol can no longer appear to declare an assessment behavior the instrument will not perform -- neither by an unsupported value nor by an unrecognized key. The silently-dropped-declaration family, first proven executable at `c839c3a`, is closed at the load seam. The execution-source aggregate has changed at `b1a96a1`; the two gamma-2 protocol identities may now freeze against it, once, per the freeze-once house law.
