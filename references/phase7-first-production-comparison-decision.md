# Phase 7 first production comparison decision

**Status:** ARCHITECT DECISION — QUESTION AND POPULATION SELECTED / COMPARABILITY PREFLIGHT REQUIRED

**Lane:** `COMPARISON_DESIGN`

**Decision date:** 2026-08-15

**Decision baseline:** Foundry `5fb8d97a9cd90edd481d63323047bd0b4ea2126c`; live AUREA `main` rechecked at `86f514875a8e49cbaa282cc990829a9953fbbd82`.

## Authority and boundary

This decision selects the first production comparative question and its exact source population. It does not construct a comparison package, select a comparison class, establish direct comparability, create a human-review attestation, or authorize a generated view.

It is a Foundry comparison-design decision only. It makes no causal, ranking, standing, trust, admission, consumer-selection, integration, truth, goal, action, or AUREA authority claim.

## Selected comparative question

> Across the accepted Qwen3-4B PRIMARY_NON_THINKING revision-1 and revision-2 histories on the frozen 18-case corpus, what strict exact-interface outcome observations differ or remain stable, while preserving protocol/execution-source differences and making no causal, ranking, standing, trust, or integration claim?

The following identities are reserved for a later authorized construction pass; this decision does not instantiate them:

| Future object | Reserved identity |
| --- | --- |
| Comparison | `CMP-QWEN3-4B-PRIMARY-R1-R2-001` |
| Strict dimension | `DIM-QWEN3-4B-PRIMARY-R1-R2-STRICT-001` |
| Population | `POP-QWEN3-4B-PRIMARY-R1-R2-18CASE` |

## Exact population decision

The selected population intentionally contains **one capability represented by two exact experiment-history/execution-profile members**:

| Member | Capability | Exact history | Execution profile | Native artifact |
| --- | --- | --- | --- | --- |
| `MEMBER-QWEN3-4B-PRIMARY-R1` | `CAP-QWEN3-4B-GGUF-Q4-K-M-001` | `EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@1` | `EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@1#execution-profile-v1` | `experiments/qwen3-4b-pilot-v1/records/EXP-QWEN3-4B-FOUNDATION-PRIMARY-001/revision-1/experiment-record.v1.json` |
| `MEMBER-QWEN3-4B-PRIMARY-R2` | `CAP-QWEN3-4B-GGUF-Q4-K-M-001` | `EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@2` | `EXP-QWEN3-4B-FOUNDATION-PRIMARY-001@2#execution-profile-v1` | `experiments/qwen3-4b-pilot-v1/records/EXP-QWEN3-4B-FOUNDATION-PRIMARY-001/revision-2/experiment-record.v1.json` |

Capability identity is not population identity. The comparison question is scoped to the two exact histories and their fixed execution-profile views; it does not turn their observations into a capability-wide property.

## Observed and source-derived facts

The following facts were mechanically checked against the two native experiment records at the decision baseline:

- both artifact paths resolve, validate under the governed experiment-record schema, and resolve to the stated exact native history identities;
- both histories cite `CAP-QWEN3-4B-GGUF-Q4-K-M-001` and the same accepted model artifact;
- both carry the same ordered 18 revisioned `case_refs` and corpus aggregate SHA-256 `cf2dff8a7954427d2fc5f7851a61f4e56ea3b0bc7f9332fd2d8d70004c8bb348`;
- both use condition `PRIMARY_NON_THINKING`, two attempts, 18 cases per attempt, seed `424242`, and the same temperature, `top_p`, `top_k`, `min_p`, and presence-penalty settings;
- both use the same llama.cpp runtime family, model argument, executable identity, hardware description, and accepted model artifact;
- both histories are `COMPLETED`, have no failures or abstentions, and carry repeatability records with two attempts, seeds `[424242, 424242]`, and `identical_observations: true`;
- each history has 36 native `deterministic expectation match` measurements: 18 cases by two attempts. Across the selected histories there are 72 intended strict bindings and 72 distinct governed derivation files after resolving each record-relative derivation reference against its exact history revision;
- the measurement IDs and record-relative derivation references repeat across revisions, so neither is globally identifying by itself. Every later binding must retain the exact history identity and governed history-relative derivation source.

The formal construction-source path/hash freeze is deliberately deferred to the comparability-preflight gate. The checks above are decision inputs, not a comparison-manifest source freeze.

### Preserved execution-profile differences

The accepted fixed `EXECUTION_PROFILE_SEMANTICS` projection detects a difference between the two histories. At minimum, the later preflight must preserve:

| Field | Revision 1 | Revision 2 |
| --- | --- | --- |
| Pilot implementation | `0.5.0` | `0.6.0` |
| `protocol_sha256` | `279b1f20d6b805d262dce1db68105f051c919d506782ade2d4bded2ede2e182d` | `5971ec9a3eca436316d11cccf18e699763748e0dbbc8b08cd146ba7b6bdb73fc` |
| `execution_source_aggregate_sha256` | `904edc6b93435a62ac3589c9d6b32ab052c78c8004676a2408646ed1b2f86b6f` | `d4be9428807271533bb9f3e3702007248d129c5067c4f9475643fd62832e191f` |

The differences are not interpreted away. The Phase-5 description of revision 2 as a path-budget correction does not establish semantic irrelevance for this comparison.

## Dossier treatment

The accepted dossier `DOS-QWEN3-4B-GGUF-Q4-K-M-001@1` remains valid capability evidence but is not a load-bearing population source for this history/profile-scoped question. It is not duplicated, and this population is not described as dossier-to-dossier.

Comparison-manifest v1 requires the `dossier_refs` field but permits it to be empty. The current representation therefore does not require or benefit from inserting the dossier for symmetry. The selected construction design leaves it non-load-bearing; any future change to that treatment would require separate justification without changing the population or duplicating the dossier.

## Intended later evidence surface

The first production comparison is deliberately limited to `STRICT_TASK_OR_INTERFACE_OUTCOME`.

If construction is authorized after preflight, its intended native evidence surface is:

`18 accepted seed cases × 2 attempts × 2 exact histories = 72 strict observations`

Each evidence item must retain:

- exact native history identity;
- exact `measurement_id`;
- exact `case_ref`;
- exact boolean value;
- exact native record-relative derivation-chain identity;
- exact governed derivation source resolved under that history revision; and
- comparison-v1 measurement epistemic status `NOT_DETERMINABLE_FROM_RECORD`.

Experiment-record v1 binds each measurement to a derivation chain but not to an exact derivation step or output, so no stronger measurement epistemic status is authorized.

This evidence surface does not normalize or strip the Qwen wrapper, substitute the post-hoc exact-wrapper diagnostic, or convert strict expectation matching into substantive correctness. It contains no aggregate score, rank, winner, or standing.

## Weak-anchor disposition for this population

The first production population excludes:

- capability `CAP-QWEN3-0.6B-GGUF-Q8-0-001`; and
- history `EXP-QWEN3-0.6B-WEAK-ANCHOR-PRIMARY-001@1`.

The native weak-anchor history contains 27 revisioned cases: the 18 seed cases plus nine metamorphic variants. Each selected 4B history contains the 18 seed cases only. The accepted calibration contrast derived a seed-only contrast, but that report is not a native Option-C construction source, and comparison v1 has no governed structural subset-population field. This decision therefore does not manufacture a subset identity or promote the weak anchor to a dossier-backed peer.

This exclusion is local to the first population and does not resolve the weak anchor's future evidence role. A later comparison may separately decide among:

1. calibration-context only;
2. independently accepted dossier-backed peer; or
3. explicitly labeled evidence-level contextual contrast.

No role is selected merely for implementation convenience.

## Comparability remains unresolved

No comparison class is selected by this decision. In particular, the population is not yet `DIRECTLY_COMPARABLE`, `CONTEXTUAL_ONLY`, `NOT_COMPARABLE`, or `NOT_DETERMINABLE_FROM_RECORD` for the intended dimension.

The current accepted validator supplies the following preflight routing. These observations identify available mechanics and review ownership; they are not requirement dispositions or attestations:

| Accepted requirement | Current preflight route and observed state |
| --- | --- |
| `CORPUS_AND_CASE_REVISIONS` | Fixed native projection is available and mechanically equal for the selected histories. |
| `EXPECTED_OUTCOME_DEFINITIONS` | No fixed deterministic equivalence projection; substantive human review remains required. |
| `POPULATION_AND_DENOMINATOR` | No fixed v1 projection; exact denominator and exclusion semantics require human review. |
| `CANDIDATE_VISIBLE_INTERFACE` | No fixed deterministic equivalence projection; substantive human review remains required. |
| `SCORING_AND_ASSESSMENT` | No fixed deterministic equivalence projection; substantive human review remains required. |
| `EXECUTION_PROFILE_SEMANTICS` | Fixed native projection is available and mechanically different because protocol/execution-source and environment identities differ; semantic treatment requires human review and the divergence must remain visible. |
| `ATTEMPT_AND_REPEATABILITY_SCOPE` | Fixed native projection is available and mechanically equal for the selected histories. |
| `MEASUREMENT_DEFINITION_AND_UNITS` | Exact native measurement-definition equality mechanics are available; all 36 intended measurements per history currently agree on name, method, and unit. Exact bindings still require preflight enumeration. |
| `FAILURE_ABSTENTION_AND_MISSINGNESS_TREATMENT` | No fixed deterministic equivalence projection; substantive human review remains required even though both histories report no failures or abstentions. |
| `RECONSTRUCTABLE_PROVENANCE` | Independent native provenance-sufficiency mechanics are available; all 72 intended history-relative derivation files currently resolve, validate, and pass status-inheritance checks. Formal construction-source binding remains for preflight. |

A builder or model cannot manufacture the human-review gate. No `comparison-review.v1` record is created by this decision.

## Proposed AUREA context

None. Comparison-manifest v1 makes `proposed_context` optional, and this question proposes no AUREA consumer, role, integration, model/tool egress, standing source, truth source, goal authority, or action authority. No context is invented to populate a future manifest.

The live AUREA `main` checkpoint remains `86f514875a8e49cbaa282cc990829a9953fbbd82`. No governed drift from the recorded Foundry freshness checkpoint was found, so `AUREA_DIRECTION_REFERENCE.md` requires no change.

## Next justified gate

A separate comparability-preflight pass must:

1. freeze the exact native source paths and byte hashes;
2. enumerate all 72 intended expectation-match measurement bindings under their exact histories;
3. enumerate and validate the required native history-relative derivation chains;
4. run the current ten-requirement mechanics without creating a real comparison package;
5. identify exactly which requirements are deterministically established, divergent, or require human interpretation;
6. produce a human-review packet for genuinely interpretive requirements without synthesizing review attestations; and
7. leave every unresolved requirement unresolved.

Only after that gate may an architect/reviewer authorize construction of a real comparison manifest and strict dimension record. Generated-view implementation, any post-v1 aggregate proposal, the weak anchor's global role, next-capability selection/acquisition/execution, Phase 8, Phase 9, AUREA-directed model/tool egress, and the Shadow Harness remain separately unresolved and unauthorized.
