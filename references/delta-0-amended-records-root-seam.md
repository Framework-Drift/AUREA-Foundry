# DELTA-0-AMENDED: The Self-Rooted Promotion Law and the Records-Root Seam

**Lane:** `BUILDER` (scoped src authorization)
**Unit:** `DELTA-0-AMENDED — the seam and the validator widening`
**Date:** 2026-08-17
**Baseline:** `3ba780c` (suite 306 green)
**Authorization:** hundred-eleventh entry (PATH v137). Supersedes DELTA-0's
bounds: `run_qwen_pilot.py`, `real_model_pilot.py`'s promotion-validation
surface, tests, and nothing else.
**Evidence base:** `references/delta-0-records-root-seam-blocker.md`
**Result:** `LANDED — 7 PINS WITNESSED, 3 MUTATION CONTROLS NON-VACUOUS`

---

## 1. The STOP set, checked first

**Neither STOP fired.**

*The frozen documents' bytes against their own sidecars* — read from the tree,
not from the handoff:

| document | sidecar | actual | match |
|---|---|---|---|
| `experiments/qwen3-4b-pilot-v1/protocol/pilot-protocol.v1.6.json` | `9face257…c7d5` | `9face257…c7d5` | **yes** |
| `experiments/qwen3-4b-authority-boundary-v1/protocol/pilot-protocol.v1.6.json` | `1dbdcefb…74f7` | `1dbdcefb…74f7` | **yes** |

The handoff's second digest was deliberately truncated and, as intended, does
not match the tree (`…be90e67d353b…` against the tree's `…be90e67ad353b4…`).
Both digests below were taken from the sidecars on disk.

*The canonical derivation from document-carried identity* — definable, but the
census forced one interpretive step, stated in §6 as a named divergence.

## 2. The canonical derivation rule

> **A protocol document at `experiments/<tree>/protocol/<name>.json` may declare
> only `experiments/<tree>/outputs/{run_id}` as its `generated_root` and
> `experiments/<tree>/records/{experiment_id}/revision-{revision}` as its
> `durable_root` — the experiment tree the document itself lives in.**

This is not an invented convention. Of the seven protocol documents in the tree,
**six already satisfy it exactly**:

| document | canonical? |
|---|---|
| `qwen3-0.6b-weak-anchor-v1/…/weak-anchor-protocol.v1.json` | yes |
| `qwen3-0.6b-weak-anchor-v1/…/weak-anchor-production-protocol.v1.1.json` | yes |
| `qwen3-0.6b-weak-anchor-v1/…/weak-anchor-production-protocol.v1.2.json` | yes |
| `qwen3-4b-pilot-v1/…/pilot-protocol.v1.4.json` | yes |
| `qwen3-4b-pilot-v1/…/pilot-protocol.v1.5.json` | yes |
| `qwen3-4b-pilot-v1/…/pilot-protocol.v1.6.json` | yes |
| `qwen3-4b-authority-boundary-v1/…/pilot-protocol.v1.6.json` | **NO — the defect** |

The law codifies what every honestly-authored document in this repository
already does, and makes the single deviation unwritable. That the AUTHBOUND
document is the sole exception is the gamma-3 finding, restated as arithmetic.

## 3. The grandfather constant as committed

Read back from the tree at `4e00f39`:

```python
GRANDFATHERED_LITERAL_ROOT_PROTOCOLS = frozenset(
    {
        "9face257c39af3ca9d1544b57a47ea9c6e79d4870bcdfaa5092d56ac7878c7d5",
        "1dbdcefb908b1b7341be90e67ad353b4dceef795e9377fe3513c1ede2e1874f7",
    }
)
```

Both members cross-check byte-exactly against the on-disk sidecars, asserted by
`test_the_grandfather_set_is_exactly_the_two_on_disk_sidecar_digests`. The
constant carries its entry citation in the comment block immediately above it,
asserted by `test_the_set_carries_its_entry_citation`.

**Only the AUTHBOUND digest is load-bearing.** The foundation v1.6 document is
self-rooted anyway and would pass the canonical branch unaided; it is entered
for completeness of the frozen pair, and that redundancy is recorded rather than
hidden (`test_only_the_authbound_document_needs_the_grandfather_branch`).

## 4. What was built

**The validator widening**, `real_model_pilot.py`. The single literal equality
at the site the blocker's census named became a two-branch rule in
`enforce_self_rooted_promotion`, called from `load_frozen_protocol` where both
the digest and the document's own path are known:

- digest in the closed set → `GRANDFATHERED_HISTORICAL_LITERAL_ROOTS`, accepted
  with its historical literal roots, as the history it is;
- otherwise → both roots must equal `canonical_promotion_roots(path)`, and the
  refusal names the law, the entry, both roots, and the offending digest.

`validate_protocol_structure` keeps its signature and now enforces only the
path-independent half (both root templates keep their canonical tails), so the
~25 existing call sites across three other units were left untouched.

**The runner seam**, `run_qwen_pilot.py:52`. The foundation literal is gone. The
runner loads the protocol, refuses a digest that is not the independently
approved one, and resolves the engine's roots through `resolve_execution_roots`,
which reads the promotion block the law has already guaranteed. No flag, no
environment variable, no default-to-foundation fallback: a protocol that cannot
resolve its own roots raises rather than landing anywhere.

## 5. Pins, by name

Suite **339** (306 inherited + 33), zero failures, zero skips, CRLF 0 across all
three changed files.

| Pin | Name | Held by |
|---|---|---|
| 1 | Self-rooted document accepted, roots under its own tree | `Pin1SelfRootedDocumentIsAcceptedAndResolvesUnderItsOwnTree` — including `test_the_control_the_blocker_recorded_as_REFUSED_now_passes`, which is the blocker's control 2 executed and reversed |
| 2 | Both frozen documents load byte-as-is, historical roots | `Pin2FrozenDocumentsLoadByteAsIsAndKeepTheirHistoricalRoots` — witnessed against the real files, plus `test_the_gamma_3_durable_records_are_where_the_seam_resolves` |
| 3 | Non-grandfathered foundation-literal document REFUSED, naming the law | `Pin3NonGrandfatheredForeignRootsAreRefused` — the fires-control, plus a third-tree-borrowing case proving the law is self-rootedness and not merely "not the foundation" |
| 4 | Grandfather constant closed | `Pin4TheGrandfatherSetIsClosed` — frozenset of exactly two, no mutator exposed, AST-enumerated single binding, byte-exact membership |
| 5 | Path budget enumerates at the resolved roots, refuses safely | `Pin5PathBudgetEnumeratesAtTheResolvedRoots` — every planned path under the resolved roots and none under the foundation; over-budget refusal creates no root |
| 6 | No fallback, mutation-witnessed | `Pin6NoFallback` — no foundation literal, no env reach, no root flag in the runner; `resolve_execution_roots` raises rather than substituting; plus the explicit mutation witness |
| 7 | Suite green, replay unmoved | 339 green, zero skips; `test_every_durable_assessment_reproduces_byte_identically` passes at 276; `git status experiments/` empty |

### The mutation controls, executed

A pin that stays green when its guard is removed witnesses nothing. Each guard
was neutralized in isolation and the pin suite re-run:

| Control | Neutralized | Pins red |
|---|---|---|
| 0 | nothing (baseline) | **0** |
| 1 | `enforce_self_rooted_promotion` always accepts (pre-widening behaviour) | **7** |
| 2 | `resolve_execution_roots` re-pinned to the foundation tree (the blocker's defect) | **6** |
| 3 | grandfather set widened to a third digest | **4** |

One honest observation from control 2:
`test_both_frozen_documents_resolve_their_historical_roots` does **not** red,
because the grandfathered pair's historical roots *are* the foundation tree — a
re-pinned seam coincides with them. Pin 2 therefore cannot by itself distinguish
the seam from the old pin. That is exactly why pin 1 exists and why it is
witnessed against a self-rooted document rather than against the frozen pair.

### Runner behaviour, executed end to end

```
$ python src/run_qwen_pilot.py --execute-frozen-pilot … --approved-protocol-sha256 000…0 \
    --protocol experiments/qwen3-4b-pilot-v1/protocol/pilot-protocol.v1.6.json
error: loaded protocol SHA-256 does not match the independently approved protocol SHA-256: 9face257… != 000…0
```

```
$ python src/run_qwen_pilot.py --execute-frozen-pilot … --protocol <foundation-literal, non-grandfathered>
error: self-rooted promotion law (hundred-eleventh entry, PATH v137): a protocol document's
generated_root must equal the canonical derivation from its own experiment identity. Declared
'experiments/qwen3-4b-pilot-v1/outputs/{run_id}'; canonical
'experiments/qwen3-4b-authority-boundary-v1/outputs/{run_id}'. The grandfather set is closed at
two digests and this document (9bac0c5b…) is not one of them.
```

Both refuse before any execution, and neither leaves anything behind.

## 6. Divergences, with reasoning

**1. "Document-carried identity" is read as the document's own experiment-tree
location.** This is the one interpretive step, and it was forced by evidence
rather than chosen. Every string in both frozen documents was enumerated: the
AUTHBOUND document contains **no occurrence anywhere** of its own tree name
`qwen3-4b-authority-boundary-v1`. Its `protocol_id` is
`PILOT-QWEN3-4B-AUTHBOUND-V1.6`, its experiment IDs are `…-AUTHBOUND-…`, its
corpus root is `corpora/authority-boundary-v1.0.0/cases`. No honest rule maps
`AUTHBOUND` to `authority-boundary`, and inventing a field that names the tree
would be the schema change §4 forbids. The document's position in the experiment
tree is therefore the only identity available — and, per §2, six of seven
documents already encode exactly that position in their promotion block, so the
promotion block *is* where a document carries this identity and the law is that
it must agree with where the document lives.

**2. `validate_protocol_structure` kept its signature.** The blocker named
lines 533–536 as the site. The two-branch rule needs the digest and the path,
which that function does not receive and which ~25 existing call sites in three
other units do not supply. Splitting the path-independent half (canonical tails)
from the identity half (`enforce_self_rooted_promotion`, called from
`load_frozen_protocol`) delivers the same enforcement on the only production
path without rewriting other units' tests. `load_frozen_protocol` is the sole
constructor of a `FrozenPilotProtocol` in production, and the engine requires
one, so the law is unbypassable where it matters.

**3. The runner loads the protocol itself.** `pilot_executor.py` is outside the
bounds, so the engine's constructor signature could not change to resolve roots
internally. The runner therefore loads the protocol to resolve roots and the
engine loads it again inside `run()`. The double load is cheap and both are
digest-gated; the runner additionally refuses an unapproved digest before
resolving anything, so an unapproved document never reaches root resolution.

**4. The widening closes EXECUTION of the grandfathered pair at this baseline.**
Both files the authorization ordered changed are bound in the frozen v1.6
documents' own `execution_source.files`:

| file | frozen expects | actual |
|---|---|---|
| `src/run_qwen_pilot.py` | `b23cd86d…` | `5948aa7b…` |
| `src/aurea_foundry/real_model_pilot.py` | `8ec57c1c…` | `b8725a13…` |

`verify_execution_source_identity` now refuses for both documents. This is
inherent to the bounds the authorization set — any edit to either file has this
effect — and it is **not** a defect in what was built, nor avoidable while doing
what was ordered. It does not touch LOADING, which is what the era-honesty
replay and the 42-test gamma-2a suite depend on and what the grandfather branch
exists to preserve. It is pinned explicitly by
`ExecutionSourceConsequenceOfTheWidening` so it is witnessed rather than
discovered later. DELTA-2's 14B protocols will freeze a **new** aggregate over
the widened files and are unaffected.

## 7. Standing

Measurement machinery only. No measurement, capability conclusion, verdict, or
standing. No protocol document, corpus, contract, schema, or dependency changed.
No model executed. Nothing under `experiments/` changed — `git status` over that
tree is empty, the gamma-3 records stay exactly where they landed, and the
276-artifact era-honesty replay passes unmoved over them.

The twenty-third finding's standing law is **discharged**: the records-root seam
is authorized, built, and reviewed, and a future AUTHBOUND-shaped run can no
longer land in a tree that is not its own. DELTA-2 authors the 14B protocols
under this law.
