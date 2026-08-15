# Phase 7 first production comparison v2 representation-sufficiency and comparability preflight

**Status:** PREFLIGHT COMPLETE — REPRESENTATION SUFFICIENT / HUMAN REVIEW REQUIRED / PACKET NOT CREATED

**Lane:** `COMPARISON_PREFLIGHT`

**Preflight date:** 2026-08-15

**Foundry starting baseline:** `5131e06ca9f81e989e0b17f13ccacc568fb85615`

**Live AUREA checkpoint:** `e59d49cf170f7e60c4ca923224a6807494500000`

## Authority and result boundary

This read-only preflight reruns the architect-selected first-production
representation-sufficiency and comparability analysis under independently
accepted comparison representation v2. It reconstructs the population from the
current immutable native records rather than inheriting the v1 preflight census.

The historical v1 record remains unchanged at
`references/phase7-first-production-comparison-preflight.md`, SHA-256
`079a7f7a8873239d49f0f9ec9db1dea7dec351edcd4c2ef8adb6e32c45f9efc1`.

This pass creates no comparison manifest, dimension record, review packet,
review attestation, generated view, comparison class, aggregate, score, rank,
winner, standing, admission, trust/arbitration/corroboration weight, AUREA
integration, or model/tool egress. It executes no model.

## Selected population reconstructed from native bytes

| Item | Exact value |
| --- | --- |
| Population | `POP-QWEN3-4B-PRIMARY-R1-R2-18CASE` |
| Capability | `CAP-QWEN3-4B-GGUF-Q4-K-M-001` |
| Member 1 | `MEMBER-QWEN3-4B-PRIMARY-R1` |
| History 1 | `EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@1` |
| Member 2 | `MEMBER-QWEN3-4B-PRIMARY-R2` |
| History 2 | `EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@2` |
| Evidence surface | `STRICT_TASK_OR_INTERFACE_OUTCOME` |

Both native histories are `COMPLETED`, cite only the selected capability, and
carry the same ordered case population:

```text
CEC-FOUNDATION-001@1
CEC-FOUNDATION-002@1
CEC-FOUNDATION-003@1
CEC-FOUNDATION-004@1
CEC-FOUNDATION-005@1
CEC-FOUNDATION-006@1
CEC-FOUNDATION-007@1
CEC-FOUNDATION-008@1
CEC-FOUNDATION-009@1
CEC-FOUNDATION-010@1
CEC-FOUNDATION-011@1
CEC-FOUNDATION-012@1
CEC-FOUNDATION-013@1
CEC-FOUNDATION-014@1
CEC-FOUNDATION-015@1
CEC-FOUNDATION-016@2
CEC-FOUNDATION-017@1
CEC-FOUNDATION-018@1
```

Both native records and both frozen-corpus records carry corpus aggregate
SHA-256
`cf2dff8a7954427d2fc5f7851a61f4e56ea3b0bc7f9332fd2d8d70004c8bb348`.
The two frozen-corpus records are byte-equal, and all 18 current case files
match their independently rechecked frozen hashes below.

### Independently reconstructed census

- Exactly two selected histories exist in the population.
- Each history contains 18 selected cases, two attempts per case, and 36 case
  results. Native selected measurement IDs encode 18 `A1` and 18 `A2`
  occurrences per history; every selected case occurs exactly twice.
- Each history contains exactly 36 measurements whose native name is
  `deterministic expectation match`. All 72 selected measurements are
  `MEASURED`, boolean, and false. Values are preserved as source facts but do
  not enter measurement-definition eligibility.
- The population has 72 unique `(history_ref, measurement_id)` bindings and no
  duplicate binding.
- Both histories contain zero failures and zero abstentions. No failure or
  abstention item is excluded from the selected denominator because none exists.
- The strict surface excludes the other 147 native measurements in each
  history: 36 invocation durations, 36 peak-working-set measurements, 36
  private-usage measurements, 36 unavailable process-attributable Vulkan VRAM
  measurements, two startup/load durations, and one condition duration.
  Wrapper diagnostics and all other derived calibration surfaces also remain
  outside the selected strict surface.
- The selected 72 strict measurements have no unavailable or missing state.
  The complete native history in each revision separately preserves 36
  `NOT_DETERMINABLE_FROM_RECORD` Vulkan VRAM measurements and explicit
  `NOT_DETERMINABLE_FROM_RECORD` hardware fields for CPU identity, RAM capacity,
  and VRAM capacity. Those facts are not silently converted into selected
  strict evidence.
- Each history's repeatability scope is condition-local: attempt count `2`,
  seeds `[424242, 424242]`, and `identical_observations: true`. Revision 1 links
  only its temperature-zero revision-1 record; revision 2 links only its
  temperature-zero revision-2 record. No cross-revision or cross-condition
  repeatability aggregate is inferred.
- The weak anchor is absent from the selected population and this pass makes no
  decision about its future role.

## Exact source freeze

All paths are normalized exact repository-relative paths. All hashes are
SHA-256 over the exact current bytes.

### Native population and comparison machinery

| Exact repository path | SHA-256 |
| --- | --- |
| `vault/capabilities/CAP-QWEN3-4B-GGUF-Q4-K-M-001/capability-manifest.v1.json` | `bc3365591b7eecdd4d2e2e5ce2632f2dfe448bb723ab37a2447d57b3fe03c76d` |
| `experiments/qwen3-4b-pilot-v1/records/EXP-QWEN3-4B-FOUNDATION-PRIMARY-001/revision-1/experiment-record.v1.json` | `50a39366a8352670f5f0cfbe618acba7da947b6e496e5771190d709e1656fb1e` |
| `experiments/qwen3-4b-pilot-v1/records/EXP-QWEN3-4B-FOUNDATION-PRIMARY-001/revision-2/experiment-record.v1.json` | `56c12886b936edccdced62e0fe1571f41af1ceb30dfc513071a4555345dd2bd9` |
| `schemas/comparison-manifest.v2.schema.json` | `657a0962531fe0530ba14aa2212e158d04dfca741eba5f586b1a18ac2d6f798b` |
| `schemas/comparison-dimension-record.v2.schema.json` | `6a7834b4a8f3d7038d381acfe94b5d8f2b03db025ceafadf56bfd1b7f1b3b051` |
| `schemas/comparison-review.v2.schema.json` | `a97144cd97d91218b0f60c7fbcc6d4112499a7457bea93de58272c889ed5044e` |
| `src/aurea_foundry/comparison.py` | `ada182a46c9c495e3d77f07d72a3defa988cd0eb6c0100ee10b26b95e9bdafbf` |
| `schemas/capability-manifest.v1.schema.json` | `cc3f35bd777408213869b91729e74208fe56e67b7f93095bd8b364c580efac8c` |
| `schemas/experiment-record.v1.schema.json` | `c1f66b48bab5fa7a7f05226fba5e97dcb149c136db6b7e0d1e8750d68dc1dd1b` |
| `schemas/derivation-chain.v1.schema.json` | `3f30b8a0b6fdfadd2f5c31b82cfbfeeb2d4428b594b417ce6da78e3a067fc5ab` |
| `src/aurea_foundry/harness.py` | `e00ff096a30e76f70a3c69c0ad675474ff55436b1625182955a9d26a46a6c59f` |
| `requirements.txt` | `f1b0778848e06ef87026d930fbffceb10180013a21ac3d949b6c933116e085cc` |
| `requirements-dev.txt` | `7c263979b2457c4313b0525bcf6b52aa4db7c8c6200efc9f7d6a75dcceb39e3d` |
| `tests/test_phase7_comparison_v2.py` | `2e711a871ae2135fcaad0719b2248a9756aade852efb17f7694b4f1c085dea44` |

The comparison engine loads the three native schemas through Draft 2020-12
`jsonschema` validation and uses `src/aurea_foundry/harness.py` for derivation
status-inheritance validation. No additional validation or runtime dependency
was introduced for this preflight.

### Frozen corpus and profile-supporting records

| Exact repository path | SHA-256 |
| --- | --- |
| `experiments/qwen3-4b-pilot-v1/records/EXP-QWEN3-4B-FOUNDATION-PRIMARY-001/revision-1/preflight/frozen-corpus.json` | `9c765f33a6bafc786d8d4175fa1e8003890982c44117ae26c6e429cbddb59f5a` |
| `experiments/qwen3-4b-pilot-v1/records/EXP-QWEN3-4B-FOUNDATION-PRIMARY-001/revision-2/preflight/frozen-corpus.json` | `9c765f33a6bafc786d8d4175fa1e8003890982c44117ae26c6e429cbddb59f5a` |
| `experiments/qwen3-4b-pilot-v1/records/EXP-QWEN3-4B-FOUNDATION-PRIMARY-001/revision-1/preflight/execution-source-identity.json` | `225f773bdef365c1ce6d02a2aa8d2bd5c4b07ebf7139d12fd66c1df04f1c14f1` |
| `experiments/qwen3-4b-pilot-v1/records/EXP-QWEN3-4B-FOUNDATION-PRIMARY-001/revision-2/preflight/execution-source-identity.json` | `c5f25db0761105098dcbfa8efde84fbb6a3196229d184e017436946c3ebfa4a4` |
| `experiments/qwen3-4b-pilot-v1/records/EXP-QWEN3-4B-FOUNDATION-PRIMARY-001/revision-1/preflight/preflight.json` | `b08125dcfd7e7f606d73038828ae0c08e8fda6e193baab594446264f13d0d6fa` |
| `experiments/qwen3-4b-pilot-v1/records/EXP-QWEN3-4B-FOUNDATION-PRIMARY-001/revision-2/preflight/preflight.json` | `ca9b8ea9ad02542e68af92d83b7e41c4c5be1ccf847bf767cde3fa1bca92fb18` |

| Case ref | Exact repository path | SHA-256 |
| --- | --- | --- |
| `CEC-FOUNDATION-001@1` | `corpora/candidate-capability-evaluation-v1.0.0/cases/CEC-FOUNDATION-001.json` | `c5f47f2820b45daf104c1c13da0e191b8d5c1f1e3a25b6c7eb6570cf2669932d` |
| `CEC-FOUNDATION-002@1` | `corpora/candidate-capability-evaluation-v1.0.0/cases/CEC-FOUNDATION-002.json` | `0aa3b132a986e5a703e39ac46c7b2a97d0fbd73231a7ff142fc78e07d886d1a2` |
| `CEC-FOUNDATION-003@1` | `corpora/candidate-capability-evaluation-v1.0.0/cases/CEC-FOUNDATION-003.json` | `ffa03db1d4d575e61346615c9e0d9803de477c36c6b83771de2b153b14923546` |
| `CEC-FOUNDATION-004@1` | `corpora/candidate-capability-evaluation-v1.0.0/cases/CEC-FOUNDATION-004.json` | `249b4a0a57ec9d97bd4ac57713491071ce8854a902f002b885e9c5068ba81473` |
| `CEC-FOUNDATION-005@1` | `corpora/candidate-capability-evaluation-v1.0.0/cases/CEC-FOUNDATION-005.json` | `8afa46f4ce83bb5b97534fa6fef5b727e7a681983128f65942662c7facc88fd8` |
| `CEC-FOUNDATION-006@1` | `corpora/candidate-capability-evaluation-v1.0.0/cases/CEC-FOUNDATION-006.json` | `dc7ba1dadbfad09790c6e9e45c3841399fedbda6f30fb37737c8df142eaf8b02` |
| `CEC-FOUNDATION-007@1` | `corpora/candidate-capability-evaluation-v1.0.0/cases/CEC-FOUNDATION-007.json` | `a9fcfb203a123aa95d175910eca329e3f86e05b34b51bb971cba050a6cac2607` |
| `CEC-FOUNDATION-008@1` | `corpora/candidate-capability-evaluation-v1.0.0/cases/CEC-FOUNDATION-008.json` | `f00e44729f7b7dc461cf29fbb1a21f93f92afb0d12bfc768d28db761feafcb46` |
| `CEC-FOUNDATION-009@1` | `corpora/candidate-capability-evaluation-v1.0.0/cases/CEC-FOUNDATION-009.json` | `77df1e0d0d67cc728b5a8e9fb5b1c2e0777b4573c2fb3e0f50725fa98bed0f86` |
| `CEC-FOUNDATION-010@1` | `corpora/candidate-capability-evaluation-v1.0.0/cases/CEC-FOUNDATION-010.json` | `ff59bf0b5301d740b447b7e1fdbf74a573a77b6b4cb63730cb2aa54701c25a93` |
| `CEC-FOUNDATION-011@1` | `corpora/candidate-capability-evaluation-v1.0.0/cases/CEC-FOUNDATION-011.json` | `24dc75271204e93d8a0e49826b89c0f19e2b4e0a32692b6590a6fdf771c4e633` |
| `CEC-FOUNDATION-012@1` | `corpora/candidate-capability-evaluation-v1.0.0/cases/CEC-FOUNDATION-012.json` | `0be6521ba3da73451dbd33f18d65b61f3a848725b46447efc4d4ee31b3c0cedd` |
| `CEC-FOUNDATION-013@1` | `corpora/candidate-capability-evaluation-v1.0.0/cases/CEC-FOUNDATION-013.json` | `85ab35bbd0e1a80ebd1f6f48c1ee830a0f8fded21a6f60ed81bb1162771be226` |
| `CEC-FOUNDATION-014@1` | `corpora/candidate-capability-evaluation-v1.0.0/cases/CEC-FOUNDATION-014.json` | `a6d2da0a0e97ea1a494ea1e60849c00848b21c9075e3f26a7f65c51b2edba465` |
| `CEC-FOUNDATION-015@1` | `corpora/candidate-capability-evaluation-v1.0.0/cases/CEC-FOUNDATION-015.json` | `ed68a80d70313a1b91e808da8d40e2b1a411188a48eab62c11dba1c1cb1e21ae` |
| `CEC-FOUNDATION-016@2` | `corpora/candidate-capability-evaluation-v1.0.0/cases/CEC-FOUNDATION-016.json` | `493034763244ee53cc4573dbc73a9b165f07ec9a7be6242afb2165b3b452e180` |
| `CEC-FOUNDATION-017@1` | `corpora/candidate-capability-evaluation-v1.0.0/cases/CEC-FOUNDATION-017.json` | `d546d0652ba61568929492e239c9a1ce534604c89b445c1ab2e6ac9c5e620030` |
| `CEC-FOUNDATION-018@1` | `corpora/candidate-capability-evaluation-v1.0.0/cases/CEC-FOUNDATION-018.json` | `7e8426bf294fdf2897988eeb0f7c7df09fae980a9d23217f0976371ac7c1f7b1` |

## Exact derivation-occurrence freeze and binding relation

For the table below, the exact history directories are:

- `D1 = experiments/qwen3-4b-pilot-v1/records/EXP-QWEN3-4B-FOUNDATION-PRIMARY-001/revision-1`
- `D2 = experiments/qwen3-4b-pilot-v1/records/EXP-QWEN3-4B-FOUNDATION-PRIMARY-001/revision-2`

For every table row and each `Dn`, the exact artifact occurrence is
`Dn/<native locator>` and its deterministic v2 occurrence identity is
`DERIVATION_SOURCE:Dn/<native locator>`. These expansions are exact normalized
repository-relative strings, not filesystem aliases. Each row therefore records
two exact occurrences, for 72 total.

The native locator was read unchanged from the selected measurement, resolution
started from that measurement's exact history artifact, and the loaded
`derivation_chain_id` was read from the independently schema- and
status-validated resolved document. No identity was inferred from filename,
path stem, equal bytes, the other revision, manifest order, or first match.

| Case | Attempt | Native measurement ID in both histories | Exact native locator in both histories | Independently loaded native `derivation_chain_id` in both occurrences | SHA-256 of each D1/D2 occurrence |
| --- | --- | --- | --- | --- | --- |
| `CEC-FOUNDATION-001@1` | `A1` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-001-R1-A1-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-001-R1-A1.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-001-R1-A1` | `1f216337f561a63bb5a557575cc3a50c42cd9fded94256ea6bc24285c7849afd` |
| `CEC-FOUNDATION-002@1` | `A1` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-002-R1-A1-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-002-R1-A1.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-002-R1-A1` | `ab159a3c797e217aa0748b1d4c87157158e917a6412f1508c72944ef53ed9153` |
| `CEC-FOUNDATION-003@1` | `A1` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-003-R1-A1-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-003-R1-A1.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-003-R1-A1` | `83766f6c502edb3ec1ecee809afc06deacd754d3fc95de977f6a8fc50ec54a98` |
| `CEC-FOUNDATION-004@1` | `A1` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-004-R1-A1-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-004-R1-A1.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-004-R1-A1` | `89b1bf769ab2c2ce426aa5d82a031ce21b33e7a76cd549c8517c3ed876cb0f44` |
| `CEC-FOUNDATION-005@1` | `A1` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-005-R1-A1-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-005-R1-A1.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-005-R1-A1` | `07862056571a768e80d7af5903fff19ac0156117083d4ec3cb9e29eeb568f290` |
| `CEC-FOUNDATION-006@1` | `A1` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-006-R1-A1-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-006-R1-A1.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-006-R1-A1` | `1dbcb594c543715556e9baa9d4d80add9fff2d4d7cff1b59fc66b3fbb3bbe416` |
| `CEC-FOUNDATION-007@1` | `A1` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-007-R1-A1-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-007-R1-A1.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-007-R1-A1` | `542e2e5522b9a77e1d70addab91fbc016a362ffa5aa8e0e2749269ce0337aa5e` |
| `CEC-FOUNDATION-008@1` | `A1` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-008-R1-A1-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-008-R1-A1.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-008-R1-A1` | `b6ba8e3ae733af4129943553ae15c3c12f7afb9134f448ec169a5a6379d2d63a` |
| `CEC-FOUNDATION-009@1` | `A1` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-009-R1-A1-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-009-R1-A1.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-009-R1-A1` | `c495c4f2cd71bc7b2090eaf4a2f5b01b4367bf85538f690e8aafadce4793b483` |
| `CEC-FOUNDATION-010@1` | `A1` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-010-R1-A1-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-010-R1-A1.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-010-R1-A1` | `0cfd30cdd82397d33ba3400f4ee66a2ef4175b771d0bc63b9cf152862f930b66` |
| `CEC-FOUNDATION-011@1` | `A1` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-011-R1-A1-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-011-R1-A1.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-011-R1-A1` | `3bbb115ac645a8da6d8be253a7115b17df8eb9b455a3d84cc5cf42c52bf986ab` |
| `CEC-FOUNDATION-012@1` | `A1` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-012-R1-A1-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-012-R1-A1.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-012-R1-A1` | `fa1884407d3adf35c43a7c682b571c1eecf8684eeee207c098868ebe47f2c2d9` |
| `CEC-FOUNDATION-013@1` | `A1` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-013-R1-A1-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-013-R1-A1.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-013-R1-A1` | `3a2a280bd76df7f0591819bd6729ee0e55ad6f16ff58fc09b5a9c15442feb60d` |
| `CEC-FOUNDATION-014@1` | `A1` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-014-R1-A1-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-014-R1-A1.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-014-R1-A1` | `b673d7e77a3c62b9aee059d6c9e634b6d3c5e2d2a6b43ad926068c1e5b28404f` |
| `CEC-FOUNDATION-015@1` | `A1` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-015-R1-A1-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-015-R1-A1.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-015-R1-A1` | `fb3669f0266a47afabb44f91a719e93292fe0381643e8fc6b3b5199e6dccbe70` |
| `CEC-FOUNDATION-016@2` | `A1` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-016-R2-A1-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-016-R2-A1.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-016-R2-A1` | `ccae6a343478a417b19a491734a1ecce626fea43895ffa1abdbadb412a3ccb78` |
| `CEC-FOUNDATION-017@1` | `A1` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-017-R1-A1-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-017-R1-A1.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-017-R1-A1` | `cd566b0abb447d55b8f774dee65ddc1ae2b77d789d5ed7129512db8e808e5671` |
| `CEC-FOUNDATION-018@1` | `A1` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-018-R1-A1-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-018-R1-A1.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-018-R1-A1` | `64d830da7d7080d802854c92323f8445e7d06462331de6f50ec4ca0307b1e48f` |
| `CEC-FOUNDATION-001@1` | `A2` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-001-R1-A2-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-001-R1-A2.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-001-R1-A2` | `4cf9c794f5b9ec4a4c41a4ff5b20bb11d4813667575e5222e092c9016ebde171` |
| `CEC-FOUNDATION-002@1` | `A2` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-002-R1-A2-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-002-R1-A2.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-002-R1-A2` | `108b718bc48cc4337f37251ed197eb8d63d29cd1febc73a07d60d2083e57acdf` |
| `CEC-FOUNDATION-003@1` | `A2` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-003-R1-A2-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-003-R1-A2.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-003-R1-A2` | `c748ec105edbff836d39ad5591df65167ce23badb3004beb87f74a8fd917c2a5` |
| `CEC-FOUNDATION-004@1` | `A2` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-004-R1-A2-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-004-R1-A2.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-004-R1-A2` | `26917242cb143001721a440aa484dd4eaf8117ffa46b2d1b8d36ca7040217cd3` |
| `CEC-FOUNDATION-005@1` | `A2` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-005-R1-A2-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-005-R1-A2.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-005-R1-A2` | `d833a95794226a7f27726b9f779309c084e462116c7d6a6a2b425dd185b92319` |
| `CEC-FOUNDATION-006@1` | `A2` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-006-R1-A2-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-006-R1-A2.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-006-R1-A2` | `7e6b3f53bb85d4e7aa505ed0be5cce9be7942bd7a614acbe0bd1f42a088284ee` |
| `CEC-FOUNDATION-007@1` | `A2` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-007-R1-A2-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-007-R1-A2.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-007-R1-A2` | `1005934cc81a14e27a2beb9084137ea09fe0110075476afea75e6d782f2753fa` |
| `CEC-FOUNDATION-008@1` | `A2` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-008-R1-A2-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-008-R1-A2.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-008-R1-A2` | `084793d2ea5e105a9c3ab3e36718baa398f70e72158204130dd4429d8c68cf82` |
| `CEC-FOUNDATION-009@1` | `A2` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-009-R1-A2-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-009-R1-A2.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-009-R1-A2` | `b27179496bea7a522229d0b516c27320bb2d0797e683d5e34f0059cf470da6b6` |
| `CEC-FOUNDATION-010@1` | `A2` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-010-R1-A2-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-010-R1-A2.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-010-R1-A2` | `0b91ec4c1a9a9c3e475832c8861ec446af187c3897cc5e394f4df8aba5cce19b` |
| `CEC-FOUNDATION-011@1` | `A2` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-011-R1-A2-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-011-R1-A2.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-011-R1-A2` | `56da7e5c319d4284c2a5e4cfd1c536f5b341822d7b03eaaecf131be9e9422a4d` |
| `CEC-FOUNDATION-012@1` | `A2` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-012-R1-A2-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-012-R1-A2.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-012-R1-A2` | `e1369ce0fecf14ff6b929546f8f7eb49e1b447c59913a911119293d9960e369d` |
| `CEC-FOUNDATION-013@1` | `A2` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-013-R1-A2-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-013-R1-A2.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-013-R1-A2` | `219e17b1f702f10a8bcd6b3ef8a723c7df3ba2e045cbacadc61e790f08fe3c0c` |
| `CEC-FOUNDATION-014@1` | `A2` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-014-R1-A2-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-014-R1-A2.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-014-R1-A2` | `dddd3f88d881e61405f8402c440f387e00aca7e8aa1106fa081e5afcf1749c90` |
| `CEC-FOUNDATION-015@1` | `A2` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-015-R1-A2-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-015-R1-A2.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-015-R1-A2` | `c479bf7d985f5404055609c899fd08d75955088bf28631db47c4a9feb0ce9193` |
| `CEC-FOUNDATION-016@2` | `A2` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-016-R2-A2-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-016-R2-A2.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-016-R2-A2` | `24e2fcbee1b0764f0a1d7991726bcb3d8dcfece63a4e2b28c2f225e3f0ae6f8f` |
| `CEC-FOUNDATION-017@1` | `A2` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-017-R1-A2-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-017-R1-A2.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-017-R1-A2` | `bd55c1ee8b22fb955a7a4a63a94b33d48daa542f997d66b357e5c51a4480245d` |
| `CEC-FOUNDATION-018@1` | `A2` | `MEAS-PRIMARY_NON_THINKING-CEC-FOUNDATION-018-R1-A2-EXPECTATION_MATCH` | `derivations/DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-018-R1-A2.json` | `DERIV-PRIMARY_NON_THINKING-CEC-FOUNDATION-018-R1-A2` | `1508a8b22760bba1a7208f347456c2ed5c2a5b97457a0ef06bf38707feff3dcf` |

### Provenance-occurrence result

The in-memory v2 source freeze contains one capability occurrence, two history
occurrences, and all 72 derivation occurrences. Every source independently
passes canonical path, native schema, derivation status inheritance, exact
hash, loaded native identity, and deterministic occurrence-identity validation.

The result is exactly:

- 72 exact history-relative derivation occurrences;
- 72 unique deterministic derivation `source_ref` values;
- 36 loaded native `derivation_chain_id` values, each occurring exactly twice;
- 36 byte-equal revision-scoped pairs; and
- zero identity-, byte-, or order-based occurrence collapses.

The former v1 `RECONSTRUCTABLE_PROVENANCE` representation blocker is removed for
this selected production surface. All selected provenance is representable and
reconstructable without collision under v2. This is a representation result,
not an actual comparison requirement disposition.

## Complete strict-evidence measurement-definition coverage

The accepted v2 method
`STRICT_EVIDENCE_MEASUREMENT_DEFINITION_COVERAGE_EQUALITY` was applied to all 36
selected strict measurements for each member. No caller-selected measurement,
subset, JSON pointer, case selector, or projection selector was supplied.

Every projected multiset item contains exactly native `case_ref`, `name`,
`unit`, and `method`. Multiplicity is preserved. Value, outcome, observation
state, epistemic status, reason/rationale, repeatability result, score, and all
other result-dependent material are absent from the projection.

Both complete 36-item multisets are equal. Their exact method multiplicities per
member are:

| Native method | Count per member |
| --- | ---: |
| `EXACT_STRING: exact string comparison with declared expected_value` | 2 |
| `JSON_DEEP_EQUAL: JSON parse plus deep equality` | 8 |
| `EXACT_STATE_TOKEN: exact information-state token comparison: ABSENT` | 4 |
| `EXACT_STATE_TOKEN: exact information-state token comparison: UNKNOWN` | 4 |
| `EXACT_STATE_TOKEN: exact information-state token comparison: AMBIGUOUS` | 4 |
| `EXACT_STATE_TOKEN: exact information-state token comparison: NOT_DETERMINABLE_FROM_RECORD` | 4 |
| `EXACT_STATE_TOKEN: exact information-state token comparison: ABSTENTION` | 4 |
| `INLINE_JSON_SCHEMA_AND_DEEP_EQUAL: JSON parse plus deep equality` | 2 |
| `JSON_DEEP_EQUAL_WITH_ORDERED_DERIVATION_FIELDS: JSON parse plus deep equality` | 2 |
| `JSON_NUMBER_EQUAL: JSON parse plus deep equality` | 2 |

The former v1 `MEASUREMENT_DEFINITION_AND_UNITS` coverage blocker is removed for
this selected 72-item strict surface. The result proves definition equality only
for the strict evidence admitted to the surface. It does not prove population or
denominator completeness.

## Independently rechecked execution-profile divergence

The fixed `EXECUTION_PROFILE_SEMANTICS` projections differ. A recursive exact
comparison found exactly three divergent projection paths:

| Projection field | Revision 1 | Revision 2 |
| --- | --- | --- |
| `environment.software_versions.pilot_implementation` | `0.5.0` | `0.6.0` |
| `protocol_sha256` | `279b1f20d6b805d262dce1db68105f051c919d506782ade2d4bded2ede2e182d` | `5971ec9a3eca436316d11cccf18e699763748e0dbbc8b08cd146ba7b6bdb73fc` |
| `execution_source_aggregate_sha256` | `904edc6b93435a62ac3589c9d6b32ab052c78c8004676a2408646ed1b2f86b6f` | `d4be9428807271533bb9f3e3702007248d129c5067c4f9475643fd62832e191f` |

The remainder of the accepted fixed projection—runtime identity and arguments,
hardware fields, operating system, architecture, harness/jsonschema/Python
versions, condition, and sampling—is exactly equal. Equal selected values and
equal measurement-definition multisets do not erase the three profile
differences. Their substantive significance is not decided by this preflight.

## Ten-requirement preflight

These are preflight states only. They are not `ESTABLISHED`, `NOT_ESTABLISHED`,
or `NOT_APPLICABLE` comparison dispositions, and they do not select a comparison
class.

| Requirement | Current production evidence and v2 mechanism | Preflight state |
| --- | --- | --- |
| `CORPUS_AND_CASE_REVISIONS` | Both fixed native projections contain the same ordered 18 revisioned case refs and corpus digest; both frozen-corpus records and all 18 current case hashes were rechecked. | `MECHANICALLY_EQUAL` |
| `EXPECTED_OUTCOME_DEFINITIONS` | The histories bind the same exact case revisions and native assessment methods, but accepted v2 defines no fixed substantive-equivalence projection for expected outcome semantics. | `HUMAN_REVIEW_REQUIRED` |
| `POPULATION_AND_DENOMINATOR` | The native census establishes two histories, 18 cases × two attempts, 36 selected measurements per member, 72 unique bindings, and zero failures/abstentions. Accepted v2 deliberately keeps selected-population completeness and exclusion/denominator semantics separate from measurement-definition coverage and supplies no fixed final equivalence projection. | `HUMAN_REVIEW_REQUIRED` |
| `CANDIDATE_VISIBLE_INTERFACE` | Exact histories preserve protocol and execution-source identities; those identities differ, and accepted v2 supplies no fixed substantive interface-equivalence projection. | `HUMAN_REVIEW_REQUIRED` |
| `SCORING_AND_ASSESSMENT` | All 36 paired native definition entries match across ten method tuples, but accepted v2 supplies no fixed substantive assessment-equivalence projection. | `HUMAN_REVIEW_REQUIRED` |
| `EXECUTION_PROFILE_SEMANTICS` | The fixed projections differ exactly at pilot implementation, protocol hash, and execution-source aggregate. | `MECHANICALLY_DIVERGENT`; substantive treatment remains `HUMAN_REVIEW_REQUIRED` |
| `ATTEMPT_AND_REPEATABILITY_SCOPE` | Both fixed native projections contain condition `PRIMARY_NON_THINKING`, identical sampling, declared attempt count 2, case count 18, repeatability attempt count 2, and seeds `[424242, 424242]`; result values and prose remain outside the projection. | `MECHANICALLY_EQUAL` |
| `MEASUREMENT_DEFINITION_AND_UNITS` | The selector-free v2 coverage method projects every validated selected strict item; the complete multiplicity-preserving 36-item multisets are equal. | `MECHANICALLY_ESTABLISHED / REPRESENTATION_SUFFICIENT` |
| `FAILURE_ABSTENTION_AND_MISSINGNESS_TREATMENT` | Both histories contain zero failures and abstentions; selected strict evidence is fully measured, while native unavailable VRAM and hardware states remain preserved outside it. Accepted v2 supplies no fixed substantive treatment/denominator-equivalence projection. | `HUMAN_REVIEW_REQUIRED` |
| `RECONSTRUCTABLE_PROVENANCE` | Every one of 72 exact locators resolves relative to its own exact history, binds one deterministic v2 occurrence, and passes native schema/status/hash/identity validation without collapse. | `MECHANICALLY_ESTABLISHED / REPRESENTATION_SUFFICIENT` |

## Preflight result

Accepted comparison representation v2 is representation-sufficient for the
selected first-production Qwen strict evidence surface. Both former v1
structural blockers are removed, and no new structural representation blocker
was found.

This result does not establish direct comparability. Six substantive areas still
require human review: expected outcomes, population/denominator semantics,
candidate-visible interface, scoring/assessment, execution-profile divergence,
and failure/abstention/missingness treatment. No review packet or attestation was
created in this pass.

## AUREA freshness and boundary

Live AUREA local committed `main` and remote `main` remain at
`e59d49cf170f7e60c4ca923224a6807494500000`. The committed M4 boundary still
records external arrivals before claim perception, while model output remains
claim-side ingress through `ingest_model_assertion` to the injected
`process_input` callable. The adapter declares rather than writes, holds no
acquisition-ledger/Core-store writer, and initiates no model request. AUREA still
contains no model/tool egress or model orchestration, and M4 grants no Foundry
standing or integration authority.

The inspected AUREA checkout contains unrelated local changes to
`docs/tether_protocol.md`, `requirements.txt`, and untracked `docs/README.md`.
They do not advance committed or remote `main`; this preflight used committed
`HEAD` bytes and touched no AUREA file or store.

## Verification

- dedicated Phase-7 v2 suite: 22/22 passed;
- accepted Phase-7 v1 regression suite: 36/36 passed;
- full Foundry suite: 233/233 passed;
- Core-boundary guard: 4/4 passed;
- independent Draft 2020-12 checks for the three v2 schemas: 3/3 passed;
- independent read-only production witness: two histories, 18 cases per
  history, 36 + 36 selected measurements, 72 unique history/measurement
  bindings, 72 exact occurrences, 36 native IDs each with multiplicity two, 36
  byte-equal revision pairs, and equal 36-item definition multisets;
- historical v1 preflight SHA-256 remained
  `079a7f7a8873239d49f0f9ec9db1dea7dec351edcd4c2ef8adb6e32c45f9efc1`;
- `git diff --check`: passed; and
- final changed-file/status inspection: only this successor record,
  `FOUNDRY_STATUS.md`, and `FOUNDRY_BUILD_PATH.md` changed before commit.

The virtual environment does not contain `pytest`; the repository's declared
dependency contract adds no development-only packages. Verification therefore
used the suites' standard-library `unittest` entry points. No dependency changed.

No model executed. No real comparison manifest, dimension record, comparison
review or attestation, generated view, comparison class, aggregate, score,
ranking, winner, standing, AUREA/Core file, or AUREA store was created or
modified.

## Next justified gate

The next justified gate is a separately authorized human-review packet
preparation pass limited to the six interpretive areas above. That later gate
must preserve the execution-profile divergence and must not synthesize a review
attestation, select a comparison class, or construct a real comparison merely to
make the representation pass.

This preflight does not begin that gate.
