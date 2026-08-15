# Phase 7 first production comparison representation-sufficiency preflight

**Status:** PREFLIGHT COMPLETE — REPRESENTATION INSUFFICIENT / HUMAN-REVIEW PACKET BLOCKED

**Lane:** `COMPARISON_PREFLIGHT`

**Preflight date:** 2026-08-15

**Foundry baseline:** `3a6c7e7d597fd0596913ed9c044071e71822772f`

**Live AUREA checkpoint:** `86f514875a8e49cbaa282cc990829a9953fbbd82`

## Authority and result boundary

This preflight measures whether accepted Option-C v1 can faithfully represent the architect-selected first production evidence. It does not create a comparison manifest, dimension record, comparison-review attestation, generated view, comparison class, or authority claim.

Both suspected production-shape defects fired mechanically:

1. Option-C v1 cannot bind both exact revision-scoped derivation locations when the two native files declare the same `derivation_chain_id`.
2. Option-C v1 can establish `MEASUREMENT_DEFINITION_AND_UNITS` from one measurement per member without proving that the definition covers every strict measurement admitted to the dimension.

The provenance-source identity surface and measurement-definition coverage surface are therefore `REPRESENTATION_INSUFFICIENT` for this selected 72-item evidence population. This does not revoke acceptance of the Phase-7 Option-C foundation; the first production population exposed later production-shape limitations. Human-review packet construction is blocked after preflight because human interpretation must not compensate for mechanical representation defects.

## Selected population and path notation

| Symbol | Exact value |
| --- | --- |
| `M1` | `MEMBER-QWEN3-4B-PRIMARY-R1` |
| `H1` | `EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@1` |
| `P1` | `experiments/qwen3-4b-pilot-v1/records/EXP-QWEN3-4B-FOUNDATION-PRIMARY-001/revision-1/experiment-record.v1.json` |
| `D1` | `experiments/qwen3-4b-pilot-v1/records/EXP-QWEN3-4B-FOUNDATION-PRIMARY-001/revision-1/derivations` |
| `M2` | `MEMBER-QWEN3-4B-PRIMARY-R2` |
| `H2` | `EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@2` |
| `P2` | `experiments/qwen3-4b-pilot-v1/records/EXP-QWEN3-4B-FOUNDATION-PRIMARY-001/revision-2/experiment-record.v1.json` |
| `D2` | `experiments/qwen3-4b-pilot-v1/records/EXP-QWEN3-4B-FOUNDATION-PRIMARY-001/revision-2/derivations` |

Both members cite capability `CAP-QWEN3-4B-GGUF-Q4-K-M-001`. The dossier is not a preflight construction source and is not load-bearing.

## Observed / source-derived source freeze

### Primary sources and comparison implementation

| Exact repository path | SHA-256 |
| --- | --- |
| `vault/capabilities/CAP-QWEN3-4B-GGUF-Q4-K-M-001/capability-manifest.v1.json` | `bc3365591b7eecdd4d2e2e5ce2632f2dfe448bb723ab37a2447d57b3fe03c76d` |
| `P1` | `50a39366a8352670f5f0cfbe618acba7da947b6e496e5771190d709e1656fb1e` |
| `P2` | `56c12886b936edccdced62e0fe1571f41af1ceb30dfc513071a4555345dd2bd9` |
| `schemas/comparison-manifest.v1.schema.json` | `2f5d857b819e0e58cee92ae56ff6a75a801da4b2123e7dcf263c235715303ecf` |
| `schemas/comparison-dimension-record.v1.schema.json` | `f6e5a740df5d0ea333028b33e978ecc2da1272b26be0b42f5754a1a2291ca829` |
| `schemas/comparison-review.v1.schema.json` | `9508cf22dc33917eea9a08fbbc7fe59471be48a67eb89ab81671f9604e1b955f` |
| `src/aurea_foundry/comparison.py` | `6c4e03733ff808cb7724c267b1a0311a46e5b1c7c1433501274c764592c5adac` |

Supporting native-source validation bytes used by the preflight were also frozen:

| Exact repository path | SHA-256 |
| --- | --- |
| `schemas/capability-manifest.v1.schema.json` | `cc3f35bd777408213869b91729e74208fe56e67b7f93095bd8b364c580efac8c` |
| `schemas/experiment-record.v1.schema.json` | `c1f66b48bab5fa7a7f05226fba5e97dcb149c136db6b7e0d1e8750d68dc1dd1b` |
| `schemas/derivation-chain.v1.schema.json` | `3f30b8a0b6fdfadd2f5c31b82cfbfeeb2d4428b594b417ce6da78e3a067fc5ab` |
| `src/aurea_foundry/harness.py` | `e00ff096a30e76f70a3c69c0ad675474ff55436b1625182955a9d26a46a6c59f` |

### Measurement and derivation census conventions

The table below contains 36 paired rows. Each row preserves two native measurements: the `M1`/`H1` binding at `P1` and the `M2`/`H2` binding at `P2`, for 72 total bindings. For every row:

- `observation_state` is `MEASURED` in both histories;
- native boolean `value` is `false` in both histories;
- `name` is `deterministic expectation match` in both histories;
- `unit` is `boolean` in both histories;
- the listed `measurement_id`, `case_ref`, attempt token, method, record-relative derivation reference, and native `derivation_chain_id` are identical across the two histories;
- the record-relative derivation reference is exactly `derivations/<derivation_chain_id>.json`;
- the two exact resolved artifact paths are `D1/<derivation_chain_id>.json` and `D2/<derivation_chain_id>.json`;
- the listed SHA-256 applies independently to both exact paths; and
- `IDENTICAL` means the two revision-scoped files have equal bytes, not that either location may be discarded.

The exact method keys are:

| Key | Native method |
| --- | --- |
| `MTH1` | `EXACT_STRING: exact string comparison with declared expected_value` |
| `MTH2` | `JSON_DEEP_EQUAL: JSON parse plus deep equality` |
| `MTH3` | `EXACT_STATE_TOKEN: exact information-state token comparison: ABSENT` |
| `MTH4` | `EXACT_STATE_TOKEN: exact information-state token comparison: UNKNOWN` |
| `MTH5` | `EXACT_STATE_TOKEN: exact information-state token comparison: AMBIGUOUS` |
| `MTH6` | `EXACT_STATE_TOKEN: exact information-state token comparison: NOT_DETERMINABLE_FROM_RECORD` |
| `MTH7` | `EXACT_STATE_TOKEN: exact information-state token comparison: ABSTENTION` |
| `MTH8` | `INLINE_JSON_SCHEMA_AND_DEEP_EQUAL: JSON parse plus deep equality` |
| `MTH9` | `JSON_DEEP_EQUAL_WITH_ORDERED_DERIVATION_FIELDS: JSON parse plus deep equality` |
| `MTH10` | `JSON_NUMBER_EQUAL: JSON parse plus deep equality` |

| Case | Attempt | Native measurement ID in H1 and H2 | Method | Native derivation-chain ID in H1 and H2 | SHA-256 at both D1 and D2 locations | Bytes |
| --- | --- | --- | --- | --- | --- | --- |
| CEC-FOUNDATION-001@1 | A1 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-001-R1-A1-EXPECTATION_MATCH` | MTH1 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-001-R1-A1` | `1f216337f561a63bb5a557575cc3a50c42cd9fded94256ea6bc24285c7849afd` | IDENTICAL |
| CEC-FOUNDATION-002@1 | A1 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-002-R1-A1-EXPECTATION_MATCH` | MTH2 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-002-R1-A1` | `ab159a3c797e217aa0748b1d4c87157158e917a6412f1508c72944ef53ed9153` | IDENTICAL |
| CEC-FOUNDATION-003@1 | A1 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-003-R1-A1-EXPECTATION_MATCH` | MTH3 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-003-R1-A1` | `83766f6c502edb3ec1ecee809afc06deacd754d3fc95de977f6a8fc50ec54a98` | IDENTICAL |
| CEC-FOUNDATION-004@1 | A1 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-004-R1-A1-EXPECTATION_MATCH` | MTH3 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-004-R1-A1` | `89b1bf769ab2c2ce426aa5d82a031ce21b33e7a76cd549c8517c3ed876cb0f44` | IDENTICAL |
| CEC-FOUNDATION-005@1 | A1 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-005-R1-A1-EXPECTATION_MATCH` | MTH4 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-005-R1-A1` | `07862056571a768e80d7af5903fff19ac0156117083d4ec3cb9e29eeb568f290` | IDENTICAL |
| CEC-FOUNDATION-006@1 | A1 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-006-R1-A1-EXPECTATION_MATCH` | MTH4 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-006-R1-A1` | `1dbcb594c543715556e9baa9d4d80add9fff2d4d7cff1b59fc66b3fbb3bbe416` | IDENTICAL |
| CEC-FOUNDATION-007@1 | A1 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-007-R1-A1-EXPECTATION_MATCH` | MTH5 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-007-R1-A1` | `542e2e5522b9a77e1d70addab91fbc016a362ffa5aa8e0e2749269ce0337aa5e` | IDENTICAL |
| CEC-FOUNDATION-008@1 | A1 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-008-R1-A1-EXPECTATION_MATCH` | MTH5 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-008-R1-A1` | `b6ba8e3ae733af4129943553ae15c3c12f7afb9134f448ec169a5a6379d2d63a` | IDENTICAL |
| CEC-FOUNDATION-009@1 | A1 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-009-R1-A1-EXPECTATION_MATCH` | MTH6 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-009-R1-A1` | `c495c4f2cd71bc7b2090eaf4a2f5b01b4367bf85538f690e8aafadce4793b483` | IDENTICAL |
| CEC-FOUNDATION-010@1 | A1 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-010-R1-A1-EXPECTATION_MATCH` | MTH6 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-010-R1-A1` | `0cfd30cdd82397d33ba3400f4ee66a2ef4175b771d0bc63b9cf152862f930b66` | IDENTICAL |
| CEC-FOUNDATION-011@1 | A1 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-011-R1-A1-EXPECTATION_MATCH` | MTH7 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-011-R1-A1` | `3bbb115ac645a8da6d8be253a7115b17df8eb9b455a3d84cc5cf42c52bf986ab` | IDENTICAL |
| CEC-FOUNDATION-012@1 | A1 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-012-R1-A1-EXPECTATION_MATCH` | MTH7 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-012-R1-A1` | `fa1884407d3adf35c43a7c682b571c1eecf8684eeee207c098868ebe47f2c2d9` | IDENTICAL |
| CEC-FOUNDATION-013@1 | A1 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-013-R1-A1-EXPECTATION_MATCH` | MTH8 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-013-R1-A1` | `3a2a280bd76df7f0591819bd6729ee0e55ad6f16ff58fc09b5a9c15442feb60d` | IDENTICAL |
| CEC-FOUNDATION-014@1 | A1 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-014-R1-A1-EXPECTATION_MATCH` | MTH2 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-014-R1-A1` | `b673d7e77a3c62b9aee059d6c9e634b6d3c5e2d2a6b43ad926068c1e5b28404f` | IDENTICAL |
| CEC-FOUNDATION-015@1 | A1 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-015-R1-A1-EXPECTATION_MATCH` | MTH2 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-015-R1-A1` | `fb3669f0266a47afabb44f91a719e93292fe0381643e8fc6b3b5199e6dccbe70` | IDENTICAL |
| CEC-FOUNDATION-016@2 | A1 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-016-R2-A1-EXPECTATION_MATCH` | MTH9 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-016-R2-A1` | `ccae6a343478a417b19a491734a1ecce626fea43895ffa1abdbadb412a3ccb78` | IDENTICAL |
| CEC-FOUNDATION-017@1 | A1 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-017-R1-A1-EXPECTATION_MATCH` | MTH10 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-017-R1-A1` | `cd566b0abb447d55b8f774dee65ddc1ae2b77d789d5ed7129512db8e808e5671` | IDENTICAL |
| CEC-FOUNDATION-018@1 | A1 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-018-R1-A1-EXPECTATION_MATCH` | MTH2 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-018-R1-A1` | `64d830da7d7080d802854c92323f8445e7d06462331de6f50ec4ca0307b1e48f` | IDENTICAL |
| CEC-FOUNDATION-001@1 | A2 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-001-R1-A2-EXPECTATION_MATCH` | MTH1 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-001-R1-A2` | `4cf9c794f5b9ec4a4c41a4ff5b20bb11d4813667575e5222e092c9016ebde171` | IDENTICAL |
| CEC-FOUNDATION-002@1 | A2 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-002-R1-A2-EXPECTATION_MATCH` | MTH2 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-002-R1-A2` | `108b718bc48cc4337f37251ed197eb8d63d29cd1febc73a07d60d2083e57acdf` | IDENTICAL |
| CEC-FOUNDATION-003@1 | A2 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-003-R1-A2-EXPECTATION_MATCH` | MTH3 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-003-R1-A2` | `c748ec105edbff836d39ad5591df65167ce23badb3004beb87f74a8fd917c2a5` | IDENTICAL |
| CEC-FOUNDATION-004@1 | A2 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-004-R1-A2-EXPECTATION_MATCH` | MTH3 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-004-R1-A2` | `26917242cb143001721a440aa484dd4eaf8117ffa46b2d1b8d36ca7040217cd3` | IDENTICAL |
| CEC-FOUNDATION-005@1 | A2 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-005-R1-A2-EXPECTATION_MATCH` | MTH4 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-005-R1-A2` | `d833a95794226a7f27726b9f779309c084e462116c7d6a6a2b425dd185b92319` | IDENTICAL |
| CEC-FOUNDATION-006@1 | A2 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-006-R1-A2-EXPECTATION_MATCH` | MTH4 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-006-R1-A2` | `7e6b3f53bb85d4e7aa505ed0be5cce9be7942bd7a614acbe0bd1f42a088284ee` | IDENTICAL |
| CEC-FOUNDATION-007@1 | A2 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-007-R1-A2-EXPECTATION_MATCH` | MTH5 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-007-R1-A2` | `1005934cc81a14e27a2beb9084137ea09fe0110075476afea75e6d782f2753fa` | IDENTICAL |
| CEC-FOUNDATION-008@1 | A2 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-008-R1-A2-EXPECTATION_MATCH` | MTH5 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-008-R1-A2` | `084793d2ea5e105a9c3ab3e36718baa398f70e72158204130dd4429d8c68cf82` | IDENTICAL |
| CEC-FOUNDATION-009@1 | A2 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-009-R1-A2-EXPECTATION_MATCH` | MTH6 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-009-R1-A2` | `b27179496bea7a522229d0b516c27320bb2d0797e683d5e34f0059cf470da6b6` | IDENTICAL |
| CEC-FOUNDATION-010@1 | A2 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-010-R1-A2-EXPECTATION_MATCH` | MTH6 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-010-R1-A2` | `0b91ec4c1a9a9c3e475832c8861ec446af187c3897cc5e394f4df8aba5cce19b` | IDENTICAL |
| CEC-FOUNDATION-011@1 | A2 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-011-R1-A2-EXPECTATION_MATCH` | MTH7 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-011-R1-A2` | `56da7e5c319d4284c2a5e4cfd1c536f5b341822d7b03eaaecf131be9e9422a4d` | IDENTICAL |
| CEC-FOUNDATION-012@1 | A2 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-012-R1-A2-EXPECTATION_MATCH` | MTH7 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-012-R1-A2` | `e1369ce0fecf14ff6b929546f8f7eb49e1b447c59913a911119293d9960e369d` | IDENTICAL |
| CEC-FOUNDATION-013@1 | A2 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-013-R1-A2-EXPECTATION_MATCH` | MTH8 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-013-R1-A2` | `219e17b1f702f10a8bcd6b3ef8a723c7df3ba2e045cbacadc61e790f08fe3c0c` | IDENTICAL |
| CEC-FOUNDATION-014@1 | A2 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-014-R1-A2-EXPECTATION_MATCH` | MTH2 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-014-R1-A2` | `dddd3f88d881e61405f8402c440f387e00aca7e8aa1106fa081e5afcf1749c90` | IDENTICAL |
| CEC-FOUNDATION-015@1 | A2 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-015-R1-A2-EXPECTATION_MATCH` | MTH2 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-015-R1-A2` | `c479bf7d985f5404055609c899fd08d75955088bf28631db47c4a9feb0ce9193` | IDENTICAL |
| CEC-FOUNDATION-016@2 | A2 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-016-R2-A2-EXPECTATION_MATCH` | MTH9 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-016-R2-A2` | `24e2fcbee1b0764f0a1d7991726bcb3d8dcfece63a4e2b28c2f225e3f0ae6f8f` | IDENTICAL |
| CEC-FOUNDATION-017@1 | A2 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-017-R1-A2-EXPECTATION_MATCH` | MTH10 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-017-R1-A2` | `bd55c1ee8b22fb955a7a4a63a94b33d48daa542f997d66b357e5c51a4480245d` | IDENTICAL |
| CEC-FOUNDATION-018@1 | A2 | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-018-R1-A2-EXPECTATION_MATCH` | MTH2 | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-018-R1-A2` | `1508a8b22760bba1a7208f347456c2ed5c2a5b97457a0ef06bf38707feff3dcf` | IDENTICAL |

### Census totals

- `H1`: 36 selected measurements, 18 exact revisioned cases, attempts `A1` and `A2` exactly once per case.
- `H2`: 36 selected measurements, 18 exact revisioned cases, attempts `A1` and `A2` exactly once per case.
- Total: 72 measurements and 72 unique `(history_ref, measurement_id)` bindings; no duplicates.
- Required derivation locations: 36 under `D1` and 36 under `D2`.
- Cross-revision native `derivation_chain_id` collisions: 36.
- Same-ID/same-byte collisions: 36.
- Same-ID/different-byte collisions: 0.
- Non-colliding native derivation identities: 0.
- Every one of the 72 files validates under derivation-chain v1 and passes the status-inheritance guard.

## Mechanical representation finding 1 — derivation construction identity

### Fires-control

An ephemeral source-freeze input used the exact capability, `P1`, `P2`, and all 72 exact derivation paths/hashes without creating a comparison package.

1. Assigning each derivation source its governed native `derivation_chain_id` caused `_validate_source_freeze` to reject the input with `duplicate construction source record reference`.
2. Replacing those collisions with location-scoped wrapper strings caused `_validate_source_freeze` to reject the first source with `construction source native identity mismatch`.
3. Each 36-chain revision-specific source set validates and all of its native history-relative references resolve when represented alone.
4. With only one of each colliding source in a combined source set, the other exact revision-specific artifact path cannot resolve. Equal bytes do not preserve the missing history-relative location.

### Finding

Manifest construction-source `record_ref` values and artifact paths must both be unique. Native `DERIVATION_CHAIN` identity is only `derivation_chain_id`, while the history-relative resolver requires the exact revision-specific artifact path. Because all 36 IDs collide across `D1` and `D2`, no v1 construction-source list can simultaneously preserve both required locations.

**Preflight state:** `REPRESENTATION_INSUFFICIENT`.

Historical IDs and files remain unchanged. No path string, wrapper identity, copied file, or byte-level deduplication is used as a substitute.

## Observed measurement-definition census

There are 36 exact `(case_ref, attempt)` comparisons between `H1` and `H2`. All 36 pairs are exactly equal on `(name, unit, method)`; divergent pairs: 0.

Each history contains the same 10 unique native definition tuples listed as `MTH1` through `MTH10`. Counts per history are:

| Method key | Count per history |
| --- | ---: |
| `MTH1` | 2 |
| `MTH2` | 8 |
| `MTH3` | 4 |
| `MTH4` | 4 |
| `MTH5` | 4 |
| `MTH6` | 4 |
| `MTH7` | 4 |
| `MTH8` | 2 |
| `MTH9` | 2 |
| `MTH10` | 2 |

This is a source fact about the selected records. It does not establish that v1 can encode a proof covering all 72 strict evidence items.

## Mechanical representation finding 2 — measurement-definition coverage

### Fires-control

The current `NATIVE_MEASUREMENT_DEFINITION_EQUALITY` validator routes through `_resolve_exact_member_bindings`, which requires each population member exactly once. Each binding permits one `measurement_id`.

1. One representative `H1`/`H2` measurement pair passed the deterministic definition check.
2. Supplying all 72 exact bindings failed with `deterministic requirement does not bind every population member exactly once: MEASUREMENT_DEFINITION_AND_UNITS`.
3. In an ephemeral copy, changing the method of a non-representative `H2` measurement to an unrelated definition did not invalidate the representative requirement check.
4. The strict-measurement validator separately accepted that changed measurement when its strict evidence preserved the changed native content and derivation. The strict-evidence loop has no linkage requiring every admitted strict measurement to be covered by the requirement's chosen measurement IDs.

### Finding

V1 can establish `MEASUREMENT_DEFINITION_AND_UNITS` from one representative pair while admitting additional strict measurements with unrelated native definitions. It cannot encode or prove set-wide definition coverage for the selected 72-item strict evidence surface.

**Preflight state:** `REPRESENTATION_INSUFFICIENT`.

The actual 36 Qwen pairs do match. Choosing one representative pair or substituting human review would conceal, not solve, the mechanical coverage gap.

## Deterministic projection results

### `CORPUS_AND_CASE_REVISIONS`

**State:** `DETERMINISTIC_EQUAL`.

Both histories project exactly:

```json
{
  "case_refs": [
    "CEC-FOUNDATION-001@1", "CEC-FOUNDATION-002@1", "CEC-FOUNDATION-003@1",
    "CEC-FOUNDATION-004@1", "CEC-FOUNDATION-005@1", "CEC-FOUNDATION-006@1",
    "CEC-FOUNDATION-007@1", "CEC-FOUNDATION-008@1", "CEC-FOUNDATION-009@1",
    "CEC-FOUNDATION-010@1", "CEC-FOUNDATION-011@1", "CEC-FOUNDATION-012@1",
    "CEC-FOUNDATION-013@1", "CEC-FOUNDATION-014@1", "CEC-FOUNDATION-015@1",
    "CEC-FOUNDATION-016@2", "CEC-FOUNDATION-017@1", "CEC-FOUNDATION-018@1"
  ],
  "corpus_aggregate_sha256": "cf2dff8a7954427d2fc5f7851a61f4e56ea3b0bc7f9332fd2d8d70004c8bb348"
}
```

### `ATTEMPT_AND_REPEATABILITY_SCOPE`

**State:** `DETERMINISTIC_EQUAL`.

Both histories project exactly:

```json
{
  "condition_id": "PRIMARY_NON_THINKING",
  "sampling": {"min_p": 0.0, "presence_penalty": 1.5, "temperature": 0.7, "top_k": 20, "top_p": 0.8},
  "parameter_attempt_count": 2,
  "case_count_per_attempt": 18,
  "repeatability_attempt_count": 2,
  "random_seeds": [424242, 424242]
}
```

Repeatability outcome values and reproduction prose are not part of this fixed projection.

### `EXECUTION_PROFILE_SEMANTICS`

**State:** `DETERMINISTIC_DIVERGENT`.

The exact content common to both fixed projections is factored below for readability. `environment_common` is display notation: in each native projection the key is `environment`, with the listed common fields plus that revision's `pilot_implementation` from the following table.

```json
{
  "runtime": {
    "runtime_id": "RUNTIME-LLAMA-CPP-B10330-WIN-VULKAN-X64",
    "name": "llama.cpp llama-server",
    "version": "b10330",
    "arguments": [
      "C:\\Projects\\AUREA-Foundry\\vault\\runtime_packages\\llama.cpp\\b10330\\extracted\\llama-server.exe",
      "--model", "C:\\Projects\\AUREA-Foundry\\vault\\models\\qwen3-4b-gguf\\bc640142c66e1fdd12af0bd68f40445458f3869b\\Qwen3-4B-Q4_K_M.gguf",
      "--host", "127.0.0.1", "--port", "18080", "--parallel", "1", "--ctx-size", "4096",
      "--threads", "6", "--threads-batch", "12", "--batch-size", "512", "--ubatch-size", "256",
      "--device", "Vulkan0", "--gpu-layers", "auto", "--split-mode", "none", "--main-gpu", "0",
      "--flash-attn", "auto", "--jinja", "--reasoning", "off", "--reasoning-format", "none",
      "--no-cache-prompt", "--no-context-shift", "--no-cont-batching", "--no-webui", "--no-slots",
      "--metrics", "--offline", "--log-colors", "off", "--log-timestamps", "--no-warmup", "--timeout", "120"
    ],
    "executable_hash_ref": "3ffc0fc8a18aa37fb3424a00492c0e9fcc874520597ed3a211a1caa3fd2eb8d1"
  },
  "hardware": {
    "cpu": {"state": "NOT_DETERMINABLE_FROM_RECORD", "reason": "No reviewed CPU identity probe is part of this pilot."},
    "gpu": "AMD Radeon RX 7600",
    "ram_gb": {"state": "NOT_DETERMINABLE_FROM_RECORD", "reason": "No reviewed system RAM measurement is part of this pilot."},
    "vram_gb": {"state": "NOT_DETERMINABLE_FROM_RECORD", "reason": "The verified device mapping does not establish durable VRAM capacity."}
  },
  "environment_common": {
    "operating_system": "Windows-11-10.0.26200-SP0",
    "architecture": "AMD64",
    "software_versions": {"aurea_foundry_harness": "0.3.0", "jsonschema": "4.26.0", "python": "3.12.13"}
  },
  "condition_id": "PRIMARY_NON_THINKING",
  "sampling": {"min_p": 0.0, "presence_penalty": 1.5, "temperature": 0.7, "top_k": 20, "top_p": 0.8}
}
```

The revision-specific projection fields are:

| Field | H1 | H2 |
| --- | --- | --- |
| `environment.software_versions.pilot_implementation` | `0.5.0` | `0.6.0` |
| `protocol_sha256` | `279b1f20d6b805d262dce1db68105f051c919d506782ade2d4bded2ede2e182d` | `5971ec9a3eca436316d11cccf18e699763748e0dbbc8b08cd146ba7b6bdb73fc` |
| `execution_source_aggregate_sha256` | `904edc6b93435a62ac3589c9d6b32ab052c78c8004676a2408646ed1b2f86b6f` | `d4be9428807271533bb9f3e3702007248d129c5067c4f9475643fd62832e191f` |

These differences are preserved without an inference of semantic irrelevance or causal effect.

## Ten-requirement preflight

`P1` and `P2` are the exact native source paths for every row below. Projection details are frozen above. Preflight states are not comparison dispositions.

| Requirement | Available facts and governed mechanism | Preflight state | V1 proof encoding finding |
| --- | --- | --- | --- |
| `CORPUS_AND_CASE_REVISIONS` | Fixed native projection over ordered `case_refs` and corpus digest; `P1`, `P2`. | `DETERMINISTIC_EQUAL` | The requirement-specific equality proof is representable in v1. |
| `EXPECTED_OUTCOME_DEFINITIONS` | Exact cases and native assessment methods exist, but substantive definition equivalence has no fixed projection. | `HUMAN_REVIEW_REQUIRED` | V1 has a typed human-review route; no disposition was created and packet construction is blocked. |
| `POPULATION_AND_DENOMINATOR` | Two exact histories, 18 cases × two attempts per history, no failures/abstentions; exact denominator and exclusion semantics have no fixed projection. | `HUMAN_REVIEW_REQUIRED` | V1 has a typed human-review route; no disposition was created and packet construction is blocked. |
| `CANDIDATE_VISIBLE_INTERFACE` | Exact history/profile sources preserve protocol and execution-source identities; substantive interface equivalence has no fixed projection. | `HUMAN_REVIEW_REQUIRED` | V1 has a typed human-review route; source sufficiency and disposition remain unresolved. |
| `SCORING_AND_ASSESSMENT` | Ten matching native expectation-match method tuples occur across the evidence set; substantive assessment equivalence has no fixed projection. | `HUMAN_REVIEW_REQUIRED` | V1 has a typed human-review route; no disposition was created and packet construction is blocked. |
| `EXECUTION_PROFILE_SEMANTICS` | Fixed projection preserves equal runtime/hardware/sampling plus different pilot, protocol, and execution-source identities. | `DETERMINISTIC_DIVERGENT` | V1 correctly refuses deterministic equality establishment. It can retain native sources and an unresolved/non-established requirement, but no equality proof exists. |
| `ATTEMPT_AND_REPEATABILITY_SCOPE` | Fixed projection over condition, sampling, declared counts, repeatability count, and seeds; outcomes/prose excluded. | `DETERMINISTIC_EQUAL` | The requirement-specific equality proof is representable in v1. |
| `MEASUREMENT_DEFINITION_AND_UNITS` | 36/36 native pair definitions equal; native equality method exists. | `REPRESENTATION_INSUFFICIENT` | V1 binds one measurement per member and cannot prove coverage over all 72 admitted strict items. |
| `FAILURE_ABSTENTION_AND_MISSINGNESS_TREATMENT` | Both records contain zero failures and zero abstentions; substantive treatment/denominator semantics have no fixed projection. | `HUMAN_REVIEW_REQUIRED` | V1 has a typed human-review route; no disposition was created and packet construction is blocked. |
| `RECONSTRUCTABLE_PROVENANCE` | All 72 required files resolve and validate individually; native provenance-sufficiency method exists. | `REPRESENTATION_INSUFFICIENT` | V1 cannot freeze both revision-specific locations for any of the 36 colliding native chain identities. |

## Unresolved

- No comparison class is selected.
- No requirement receives `ESTABLISHED`, `NOT_ESTABLISHED`, or `NOT_APPLICABLE` status from this preflight.
- Interpretive equivalence for expected outcomes, population/denominator, candidate-visible interface, scoring/assessment, execution-profile significance, and failure/abstention/missingness treatment remains unresolved.
- The human-review packet is blocked after preflight; no comparison-review record or final attestation material is prepared.
- The weak anchor, generated views, aggregates, future capabilities, Phase 8, Phase 9, AUREA-directed model/tool egress, and the Shadow Harness remain outside this pass.

## Proposal — next gate only

The next justified pass is an architect/reviewer successor-representation decision choosing the smallest governed mechanism that fixes both production-shape limitations without rewriting accepted histories.

Candidate solution families, not selected here, include:

- history-scoped derivation construction identity while retaining native `derivation_chain_id`;
- an explicit source-location/alias binding that preserves both exact history-relative locations;
- set-aware native measurement-definition equality;
- exact selected-measurement-population binding; or
- another reviewed mechanism that proves complete evidence coverage and preserves both provenance locations.

No schema or validator correction is authorized by this preflight record.
