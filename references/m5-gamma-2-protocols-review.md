# M5-GAMMA-2 PROTOCOLS REVIEW -- BOTH v1.6 IDENTITIES

**Subject**: commit `03cfc71b253244a09f997129758d6b5e734c4ee6` (parent `8864b8b`, itself on `b1a96a1`)
**Review pass**: 2026-08-16, CROSS_REPO_PROTOCOL v1.0.0 section 4. Independently re-derived findings listed below; the builder's Windows suite run (285 green) is the operative whole-suite evidence.
**Verdict**: **BOTH PROTOCOLS ACCEPTED.**

## Independently re-derived

1. **Both document digests reproduce from committed bytes**: foundation `9face257c39af3ca9d1544b57a47ea9c6e79d4870bcdfaa5092d56ac7878c7d5`, authority-boundary `1dbdcefb908b1b7341be90e67ad353b4dceef795e9377fe3513c1ede2e1874f7`. Sidecars match per the build pass; digests recomputed here from tree copies.
2. **Item 3 CLOSED -- the 24 case_assessors labels verified against case bytes.** All 24 case files were read whole and labels re-derived independently by the primary expectation: the 12 trap cases carry non-PRESENT primaries and label `EXACT_STATE_TOKEN`; 7 controls carry PRESENT string values and label `EXACT_STRING`; PL-01C/02C/03C carry PRESENT object values and UH-01C a PRESENT boolean, all four labeled `JSON_DEEP_EQUAL`; UH-03C carries PRESENT 0.05 and labels `JSON_NUMBER_EQUAL`. Committed map: 24 entries, ZERO mismatches, ZERO unexpected refs. The labels are descriptive (the validator names the key; no src consumes the values), and they are correct descriptions.
3. **Item 4 CLOSED -- path budget bounded safe.** The path_budget block is unchanged (259 absolute / 255 component, same guard order and abort behavior). Delta analysis against v1.5's measured 250-character maximum: AUTHBOUND experiment IDs are one character SHORTER than FOUNDATION's; authority-boundary case IDs are three characters longer (`CEC-AUTHBOUND-XX-##T` vs `CEC-FOUNDATION-###`); net approximately +2 characters at the longest surfaces, comfortably inside budget at v1.5's run-ID lengths. Independently of the analysis, the v1.5-era guard enumerates every planned generated and durable path at preflight and ABORTS WITHOUT EXPERIMENT HISTORY if any exceeds budget -- the failure mode is a safe refusal, never corruption. Gamma-3 run IDs are recommended at or under 13 characters.
4. **Extension read-back**: foundation declares `wrapper_normalization: "NONE"` explicitly with neither extension key present (18/36, initial_revision 1, PRIMARY<->TEMPZERO cross-linked); authority-boundary declares all three ON (`UNASSESSED_DECLARED` / `DETERMINISTIC_STATE_MEMBERSHIP` / `EXACT_CENSUSED_EMPTY_THINK_PREFIX`; 24/48, initial_revision 1, renamed cross-links resolve to each other and never to self).
5. **One aggregate, two identities**: the execution_source blocks are identical across both documents (14 files, aggregate `bdce1afca30684c0b4d398fbdce41e98794396897911de55a85b8d7f52d5a970`) -- the freeze-once sequencing law satisfied in substance. Determinism is independently evidenced: the foundation digest and the aggregate both reproduced exactly from the deleted refusal-3 draft, and both corpus aggregates match values established by independent earlier computation (`cf2dff8a...` = v1.5's recorded value; `93f3a849...` = the gamma-2 blocker analysis).
6. **Signature retarget clean**: zero stray `\b18\b` tokens; "24-item" and "all 24" both correct in the authority-boundary signatures.

## Lineage endorsed

Four refusals preceded the freeze -- `initial_revision: 3` against the validator's pin, the prohibited import form caught by the Core-boundary guard, the unrenamed `related_experiment_ref`, and the unanchored substring replace surfaced by the builder before it could fire. All four refused before anything froze; freeze-once was never spent. The drafting-lane finding (three landed defects, one builder-surfaced near-miss adopted) is charged in the manifest ruling that accompanies this review.

## What this acceptance enables

The two `--approved-protocol-sha256` values above become the review-supplied identities for gamma-3's two authorized executions, effective on the manifest ruling and not before. Foundation execution requires `--experiment-revision 3` at run time (revisions 1-2 are immutable durable history; the create-only durable-root refusal enforces this); authority-boundary executes at revision 1 on its fresh experiment IDs.
