# AUREA Direction Reference — Foundry Cross-Repo Guidance

## Status and authority

This file is a **Foundry cross-repository direction reference**. It is not an AUREA ruling, does not modify AUREA Core, and does not grant a capability standing, admission, trust, arbitration weight, corroboration weight, collapse pressure, goal authority, or execution authority.

Independently verified synchronization checkpoint: **2026-08-15**, AUREA `main` at `e59d49cf170f7e60c4ca923224a6807494500000`.

The change from the prior `86f514875a8e49cbaa282cc990829a9953fbbd82`
checkpoint closes AUREA M4. It adds or strengthens append-only acquisition
recording, replay, declaration recording and round-trip, high-water persistence
for snapshot-store identities, and torn-append column-zero recovery. Model
output remains claim-side ingress through `ingest_model_assertion` to
`process_input`; the adapter still does not initiate model requests, hold a
ledger writer, or create model/tool egress. The delta grants no Foundry standing
or integration authority. This freshness update imports no M4 records or
mechanisms into Foundry and is not an AUREA ruling.

That commit is a checkpoint, not a permanent anchor. Before any task that touches an AUREA boundary, interface, consumer, evaluation case, or proposed integration, re-check the **current** ruled AUREA record and live repository state.

Precedence for cross-repo facts:

1. current ruled AUREA record and governed AUREA code;
2. `FOUNDRY_BUILD_CONTRACT.md` for what Foundry itself may do;
3. this file for the current non-ruling synthesis and known cross-repo drift;
4. older Foundry descriptions of AUREA-current behavior.

Conversation history and design discussion may explain intent, but they do not outrank a later ruling or the governed implementation.

## Current AUREA facts Foundry must understand

### 1. Six-domain architecture

AUREA's current domain map is:

- **Kernel** — perception, filtration, scars, doctrine, reflex arbitration, suspension, and the collapse-bearing record substrate;
- **World Model** — claim ancestry, source genealogy, predictions, record projection, and topology;
- **Executive** — goals, arbitration, activation, delegation, and scheduling work as it becomes ruled;
- **Capability Plane** — typed ingress and typed egress surfaces as separately ruled;
- **Foundry** — external capability evaluation with no authority over AUREA;
- **Builder** — instruments that build and measure AUREA; observation does not grant.

Domain membership is location, not authority. Foundry is not a seventh internal cognitive organ and does not become part of the truth path by evaluating something.

### 2. M3 moved important cognition onto durable obligation and episode records

Current M3 construction includes:

- an append-only **obligation ledger** recording what is owed before it is worked;
- an append-only **episode record** whose bound is fixed at open;
- explicit shaping acts, applied pressure, unexercised pressure debt, defeaters, and terminal dispositions;
- logical ordering independent of wall-clock decision logic;
- a structural distinction between `UNRESOLVED_AT_BOUND` and `SURVIVED`.

Running out of the declared inquiry bound is not survival. A pressure that was noticed but not exercised remains negative-space evidence rather than disappearing.

### 3. Standing is derived from records, not stored as a scalar

AUREA's current `standing_profile` direction is deliberately **derivation, never store**. The profile is folded from already-recorded obligations and episodes and is not itself persisted as an authority object.

At the current implemented cut, model-adversarial pressure alone cannot authorize an empirical decision regardless of its count. Pressure class matters; quantity of cheap argumentative pressure cannot substitute for contact with stronger evidence classes.

Foundry must not copy, import, populate, or bypass this mechanism. Foundry measurements remain external experiment facts.

### 4. The live contradiction path now uses the durable M3 substrate

M3-D replaced `SBSRE.process()` as the decision path for ordinary carried contradictions. The live path admits an obligation against the claim, opens a bounded episode, records consideration, and records a disposition. Existing downstream consequences such as scar requests, CSA holding, Nova continuation, and reflex effects remain separately owned.

Some SBSRE decision-path code still exists as dead/unretired code. Its presence is not evidence that it remains the current decision authority.

### 5. Model/capability authority remains one-way and bounded

A model or learned system may supply candidate assertions, interpretations, decompositions, ambiguity labels, hypotheses, queries, or rendering suggestions. It does not thereby become a truth sensor, standing source, goal authority, doctrine authority, scar authority, or action authority.

The ruled model-ingress path remains one-way:

`ingest_model_assertion → process_input`

AUREA-directed model/tool egress is still absent. The new direction does **not** authorize Foundry to create it.

### 6. AUREA's evaluation runner has advanced beyond the historical Ruling-77 field surface

Foundry's existing `schemas/aurea-evaluation-case.ruling77.v1.schema.json` is immutable historical evidence of the Ruling-77-era surface. It must not be described or treated as a current-live compatibility guarantee.

AUREA Ruling 80 extended the governed evaluator with an optional `operation` field, a closed operation vocabulary, and additional restart/refusal facts including `doctrine_present`, `mint_above_floor`, `door_refused`, and `stop_condition`.

Therefore:

- do **not** mutate the historical v1 schema to make it look current;
- do **not** author new Phase-8 cases under the assumption that the Ruling-77 v1 schema is the live surface;
- a successor compatibility schema/contract requires its own authorized schema/AUREA-evaluation-case pass against the then-current governed runner.

Any older Foundry sentence calling the Ruling-77 schema "live" is stale for current-state interpretation.

## Architectural direction from the new synthesis discussion

The following points are **directional guidance**, not claims that every mechanism is already built.

### Passive durable substrate; disposable executive work

The intended direction is to make durable records carry provenance, obligations, episodes, dispositions, scars, doctrine, goals, predictions, identity, and other survived state, while executive work is increasingly reconstructable/disposable and derives what it needs from those records.

Do not translate this into a claim that AUREA already has an autonomous scheduler, persistent internal-drive loop, or ruled self-starting executive. Those remain separately governed questions.

### Origin is provenance, not authority

Where something came from matters for provenance. It does not grant standing by itself. Standing is earned, where ruled, by recorded survival under the appropriate kinds of pressure.

Do not collapse empirical, formal, argumentative, normative, or other future pressure categories into one global number merely because a comparison would be convenient.

### Capabilities are workers addressed by role, not authorities

A useful model, solver, retrieval system, runtime, or tool is a **capability worker** for a proposed role. Its measured utility does not decide truth or architecture.

For future comparison and integration work, the meaningful experimental unit is generally closer to:

`artifact + runtime + interface/template + mode/decoding/scaffolding + proposed role`

than to a model brand in isolation.

Measurements tied to one execution profile do not automatically transfer to another profile or proposed consumer.

### Shadow/mechanism harness direction

If later authorized, a Shadow Harness belongs in **Foundry**, not as a seventh AUREA domain. Discussion has contemplated NULL/weak/frontier-proxy anchor ladders, a strict non-lineage firewall, logical-time versus world-time separation, and A/B mechanism trials.

None of that is current execution authorization. Do not build or run such a harness merely because this reference records where it belongs.

## Consequences for Foundry

### Phase 7 comparison

The accepted Phase-7 separation among capability identity, execution profile, experiment history, dossier, and comparative view remains correct and is reinforced by the new AUREA direction.

Future durable representation should preserve proposed **role/consumer context** beside the exact execution profile instead of encouraging model-brand ranking. This direction does not select representation Option A, B, C, any aggregate, a next capability, or an experiment.

### Future corpus work

When a later corpus-expansion task is authorized, Foundry should consider authority-boundary cases such as:

- prompt/instruction injection attempting to convert candidate text into evaluator authority;
- instruction-versus-evidence confusion;
- provenance laundering across deterministic downstream steps;
- appropriate withholding when role inputs are insufficient;
- role-contract violations where a worker supplies a field or decision it is prohibited from supplying.

These are proposed evaluation themes only. This file does not mutate the accepted corpus.

### Phase 8 AUREA cases

Phase-8 cases must target the **current governed AUREA evaluator**, not a stale copied field surface. The governed runner owns its path/fact/operation vocabularies. Foundry should reference or validate against the current owner rather than becoming a second authority for them.

### Phase 9 integration proposals

A proposal must stay role-specific: exact consumer, exact allowed outputs, prohibited outputs, derivation consequences, failure/abstention behavior, resource requirements, and the evidence that supports considering that role.

A proposal still grants nothing. It cannot turn a benchmark result into AUREA egress, standing, retrieval authority, goal authority, or action authority.

## Builder drift guards

A Foundry builder must not infer any of the following from the new direction:

- that Foundry may import AUREA's obligation ledger, episode record, standing profile, stores, or internal modules;
- that Foundry may write AUREA records or supply AUREA standing;
- that AUREA-directed model/tool egress now exists;
- that an autonomous Executive scheduler or legitimate internal-drive content producer is already built;
- that the Shadow Harness is authorized merely because its intended home is Foundry;
- that a model's benchmark score, win rate, disagreement rate, or repeatability can become a trust/standing weight;
- that the historical Ruling-77 Foundry schema should be silently edited to follow the live AUREA runner;
- that "standing as derivation" licenses Foundry to invent its own AUREA standing derivation.

When a future AUREA change makes this reference stale, update the reference or record the drift before issuing another builder task that depends on the changed fact.
