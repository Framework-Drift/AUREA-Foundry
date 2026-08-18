# FOUNDRY CLOSEOUT REVIEW -- THE VERDICT COMMIT AND THE ERA-HONESTY EXTENSION

**Subjects**: `c1930d6` (verdict record durable) and `e61ad57` (era-honesty replay extended), on parent `391ed8e`.
**Review pass**: 2026-08-16, CROSS_REPO_PROTOCOL section 4.
**Verdict**: **BOTH ACCEPTED.**

## Independently re-derived

1. **Zero tests removed, exactly two added.** The pre-remedy test file bytes (staged in this lane's container during the gamma-2c review, before the remedy existed) were diffed against the committed tree: 40 -> 42 test functions, removed set EMPTY, added set exactly `test_the_accepted_108_remain_covered_by_name` and `test_a_mutated_durable_byte_is_caught_on_both_corpora`. Raw assert-token counts rose 85 -> 92 (this lane's substring instrument) versus the builder's AST-node 78 -> 84 -- different instruments, same conclusion: monotone growth, nothing dropped. The builder's AST diff is the more precise of the two and is endorsed.
2. **The remedy's shape is exactly the ruling's.** The test loads each v1.6 protocol through the guarded `load_frozen_protocol` and resolves that experiment's refs against `protocol.data["corpus"]["root"]` -- AUTHBOUND against the authority-boundary corpus, FOUNDATION against the foundation corpus. The KeyError died by correct resolution, not by exclusion; the per-experiment breakdown (108 + 72 + 48 + 48 = 276) is asserted explicitly, and the accepted 108 keep their own by-name assertion so extension cannot dilute the pre-AUTHBOUND property.
3. **The wrapper-shape discovery is a strengthening, on the record**: the durable AUTHBOUND artifacts carry `wrapper_normalization` immediately after `observation_id`, only when the mode is not NONE, and the replay now reproduces that exact key order and conditional presence -- the test verifies the executor's artifact SHAPE as well as its values, which it previously did not.
4. **The 285-vs-287 deviation is ADOPTED as the correct reading**: the ninety-seventh entry's "suite back to 285 green" was stale arithmetic -- the same ruling required a fires-control that necessarily adds tests. The builder did not trim to hit a number; 287 = 285 + the two ruled controls. The ruling's count was imprecise; the builder's execution was not.
5. **Records-root ruling honoured**: nothing relocated; the remedy reads each experiment's declared corpus and works around the wrong location without papering over it. The registered contradiction and the future records-root-seam requirement stand.

## What this closes

The Foundry suite is whole again at 287 green with the era-honesty property extended over 276 durable artifacts across both corpora, byte-exact, mutation-proven on both sides. `c1930d6` makes the REFUSED verdict durable bytes, satisfying the ninety-eighth entry's precondition: **M7-a's citation gate is OPEN.**
