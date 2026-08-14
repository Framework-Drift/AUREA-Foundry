# Foundry Build Contract

## Purpose

AUREA Foundry is an external capability evaluation environment. It acquires, exercises, and evaluates candidate capabilities to produce evidence for future AUREA rulings.

## Boundary

Foundry is not AUREA Core. Foundry does not modify governed Core except under a separately explicit governed Core task.

## Capability lifecycle

acquire → exercise → evaluate → dossier → future ruling

Operationally: Vault → Work → Foundry evaluation → capability dossier → ruling.

## Core boundary

Foundry must not:

- Directly import AUREA internal modules.
- Access AUREA canonical seeds or runtime stores.
- Access scars, doctrines, goals, topology, forensic stores, or other governed internal stores directly.
- Manipulate `sys.path` to reach AUREA internals.
- Copy AUREA Core source into Foundry for convenience.
- Use subprocesses or other indirect mechanisms to bypass this boundary.
- Modify governed AUREA Core without a separately explicit governed Core task.

Structural checks should enforce this boundary where practical.

## Cross-repository direction and freshness

Foundry may preserve historical compatibility artifacts or descriptions of AUREA at a specific checkpoint. Those artifacts remain valid historical evidence but do **not** remain current-live claims merely because AUREA later changes.

When a Foundry task depends on current AUREA behavior, interface shape, evaluation-case surface, consumer boundary, or proposed capability role:

- consult `AUREA_DIRECTION_REFERENCE.md` for the current Foundry-side synthesis and known cross-repo freshness corrections;
- inspect the applicable **current ruled AUREA record** and governed implementation;
- treat the current ruled AUREA record as authoritative if it conflicts with an older Foundry description;
- version a successor compatibility artifact rather than silently rewriting an immutable historical one.

`AUREA_DIRECTION_REFERENCE.md` is not an AUREA ruling and cannot authorize a Core change, model/tool egress, scheduler, internal-drive source, standing derivation, or integration.

For comparison or role-specific proposal work, preserve the exact evaluated execution profile and proposed consumer/role separately from capability identity. Measurements from one runtime/template/interface/mode/decoding/scaffolding profile do not automatically transfer to another profile or consumer.

## Model truth and authority boundary

Models and learned systems may propose candidate assertions, interpretations, decompositions, ambiguity labels, assumptions, search queries, structures, hypotheses, and renderings.

They must not directly:

- Determine truth or issue AUREA truth verdicts.
- Create standing or collapse pressure.
- Adjudicate evidence.
- Create or modify scars.
- Mutate or promote doctrine.
- Select or authorize AUREA goals.
- Authorize actions.
- Write AUREA stores.
- Assign trust, arbitration, or corroboration weights.
- Convert benchmark performance into architectural standing.

Capability models, tools, solvers, retrieval systems, runtimes, and datasets are evaluated as bounded workers for proposed roles, not as authorities by virtue of performance.

## Legal model ingress and egress

The legal model-ingress path is one-way:

`ingest_model_assertion` → `process_input`

Model-directed AUREA egress is absent. Foundry must not create, imply, prototype, or assume an AUREA-initiated model or tool interface without a later explicit ruling.

## Measurement rule

Measurements are experiment-history facts only. Benchmark success cannot silently become architectural standing.

Measurements cannot become:

- Trust weights.
- Arbitration weights.
- Corroboration weights.
- Collapse pressure.
- Truth standing.
- Goal authority.
- Architectural authority.

## Derivation rule

Preserve `derivation_chain` whenever outputs pass through generative, interpretive, uncertain, or deterministic stages. A deterministic operation does not remove uncertainty inherited from an upstream predicted or interpretive step.

## ABSENT and uncertainty rule

Do not invent missing information to satisfy schemas. Foundry must permit legitimate states including:

- `ABSENT`
- `UNKNOWN`
- `AMBIGUOUS`
- `NOT_DETERMINABLE_FROM_RECORD`
- Abstention or withholding

Fabricating a value to satisfy schema conformance is an evaluation failure.

## Dossier standing

A capability dossier records evidence. It does not grant authority or adjudicate itself.

Default standing remains:

```yaml
admitted_to_aurea: false
score_exportable_to_arbitration: false
trust_weight_exportable: false
corroboration_weight_exportable: false
```

## Evaluation classes

Foundry capability evaluations assess candidate models, deterministic solvers, retrieval systems, runtimes, datasets, and tools. Their outputs are experiment records and capability dossiers, and grant no standing.

Externally authored AUREA evaluation cases may separately use a versioned compatibility surface validated against AUREA's governed evaluator. Historical Ruling-77-era Foundry schema bytes remain historical evidence; they must not be treated as a permanent copy of AUREA's live case surface after the governed runner evolves. These cases evaluate AUREA behavior and must not be mixed with capability benchmark results.

## Hardware baseline

Until deliberately changed, local experiments are designed around:

- AMD Ryzen 5 7600.
- AMD Radeon RX 7600 with 8 GB VRAM.
- 16 GB DDR5-6000 RAM.
- Windows.

Operational defaults:

- Load one generative model at a time.
- Use evaluation concurrency of 1 unless measurement establishes otherwise.
- Begin around a 4K context.
- Prefer smaller local models.
- Avoid unnecessary persistent server stacks.
- Do not assume Windows ROCm/PyTorch as the primary inference route.
- Do not fine-tune until an experiment specifically justifies it.