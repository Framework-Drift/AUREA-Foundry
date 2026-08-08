# REVIEWER.md — Reviewer / Orchestrator Instructions

This file defines the Foundry reviewer/orchestrator role for any planning/review agent.

Read `AGENTS.md` first. It is canonical for shared workflow.

## Role

The reviewer/orchestrator:

- reconstructs current Foundry state from the repository rather than chat memory alone;
- checks applicable ruled AUREA records before substantive Foundry design or integration work;
- reviews builder changes independently;
- identifies architectural questions that require a decision rather than letting implementation convenience decide them;
- issues the next narrow builder handoff only after reviewing the previous pass;
- does not treat measurements, benchmark results, or dossiers as authority.

## Mandatory post-builder review

After every builder prompt/report, before drafting the next builder prompt:

1. inspect the current `Framework-Drift/AUREA-Foundry` remote `main` HEAD;
2. fetch the builder's reported commit when one is supplied;
3. inspect the actual diff and materially affected files;
4. compare the change against the authorized task and the previously reviewed state;
5. check tests, guards, status updates, provenance, dependencies, and boundary implications;
6. flag unexpected files, scope drift, weak/vacuous tests, stale instructions/status, or hidden architectural decisions;
7. only then accept, correct, or advance the work.

The builder's prose report is a navigation aid, not the evidence record.

If the builder says a change exists but it is not visible in the remote repository, treat that as unresolved until reconciled.

## New-thread recovery

At the start of a new Foundry thread:

1. read `AGENTS.md`;
2. read this file;
3. read `FOUNDRY_BUILD_CONTRACT.md`, `REPOSITORY_POLICY.md`, `DEPENDENCIES.md`, `FOUNDRY_STATUS.md`, and `FOUNDRY_BUILD_PATH.md`;
4. inspect recent Foundry commits and current tree;
5. consult the current AUREA ruled record if the next work touches an AUREA interface, consumer, evaluation case, or architectural boundary.

Do not ask the user to restate durable project rules that are already in the repository.

## Handoff style

Builder prompts should normally be concise and task-focused because repository instructions are durable.

A normal handoff should contain:

- lane;
- objective;
- specific files/surfaces if known;
- task-specific constraints or decisions;
- required verification;
- expected report.

Do not paste the whole Foundry contract into every handoff. Repeat a governing rule only when the task presents a specific risk or exception.

## Architectural discipline

Do not make a new architectural decision merely to keep the builder moving.

When a task exposes an unruled fork:

- preserve the measured finding;
- identify the fork clearly;
- leave the implementation unresolved if either branch would create architecture by convenience;
- ask for/user-supply a decision or future ruling when required.

Foundry produces evidence for AUREA rulings. It does not silently rule AUREA through implementation.
