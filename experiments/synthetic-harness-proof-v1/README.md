# Synthetic evaluation-harness proof v1

## Purpose

This fixture proves the first external Foundry execution path without selecting or acquiring a real model:

`case → candidate request → capability adapter → raw observation → deterministic assessment → derivation chain → experiment record`

It exercises `CEC-FOUNDATION-016@2` as a normal deterministic result, `CEC-FOUNDATION-011@1` as an explicit abstention, and `CEC-FOUNDATION-001@1` through a deliberate adapter failure. The full three-case plan runs twice so repeatability is measured rather than asserted.

The synthetic capability is a local test fixture. Its manifest grants no standing and must not be interpreted as acquisition of a candidate model.

## Architecture and boundaries

`src/aurea_foundry/harness.py` owns the reusable mechanism:

1. validate an accepted capability case with the repository's Draft 2020-12 schema;
2. project it to a `CandidateRequest`;
3. call a narrow `CapabilityAdapter`;
4. persist the exact raw output or execution outcome;
5. run a separate deterministic assessor;
6. construct and validate a governed derivation chain;
7. assemble and validate a governed completed experiment record.

`src/aurea_foundry/synthetic.py` owns the test-only adapter and proof plan. The adapter derives its multiplication result and abstention from candidate-visible input. It does not read expected answers or manufacture a pass. Fixture selection is a closed, trusted adapter-construction choice and is never forwarded in the candidate request.

Each adapter supplies a trusted derivation policy. Harness `0.2.0` supports exactly the two classifications needed at this gate: the synthetic adapter is `DETERMINISTIC` and inherits its source status, while a future generative adapter is `GENERATIVE` with `PREDICTED` output standing. Candidate output cannot set or override this classification. Deterministic downstream steps may preserve evidence-bearing standing or move to an explicit uncertainty/withholding state, but cannot invent a new evidence-bearing status.

The candidate-visible request contains only:

- case reference;
- `input`;
- `context`.

It has no general metadata dictionary and excludes `expectations`, `fabrication_traps`, expected values/states, evaluator notes, assessment results, and standing/authority information. The adapter returns an ungraded output or abstention, or raises an execution error. Only the downstream assessor creates an expectation-match measurement.

## Raw-output policy

The harness writes `raw_output` exactly as returned before parsing or assessment. Parsed values and deterministic assessment results remain separate. The proof intentionally returns leading spaces, formatted JSON, and a trailing newline so lossy normalization is detectable.

No raw-observation schema is introduced. Ordinary raw observations are generated execution artifacts. When a completed proof is deliberately promoted, the exact observation JSON files cited by its `observed_output_ref` values are copied byte-for-byte into the durable proof record. They are experiment-history evidence, not a grant of standing.

## Artifact locations

- `capability-manifest.v1.json` — durable synthetic capability identity and real SHA-256 provenance.
- `records/experiment-record.v1.json` — durable promoted proof experiment.
- `records/derivations/` — durable promoted derivation chains.
- `records/raw-observations/` — exact durable observations cited by the promoted experiment.
- `outputs/` — generated raw observations and fresh generated records; ignored by the existing `experiments/**/outputs/` rule.
- `work/temp/` and `work/tmp/` — temporary work, already ignored.

Generated outputs are not promoted automatically. Promotion into `records/` is a deliberate reviewed repository change, preventing a normal run from dirtying Git. The promoted experiment is revision 2, and every observation reference resolves within its durable `records/` tree. Repository attributes disable text conversion for promoted raw observations so checkout does not rewrite their bytes.

Test/synthetic identifiers are explicit and reproducible within this proof. This fixture does not create a production or global ID-minting authority.

## Dependencies and measurements

The harness uses Python 3.12 standard-library facilities for exact file I/O, SHA-256, platform reporting, UTC timestamps, and `time.perf_counter_ns` duration measurement. It uses the already pinned `jsonschema==4.26.0` package at runtime to validate governed input and output records.

No additional instrumentation dependency was added. RAM, GPU identity, and VRAM therefore use explicit `NOT_DETERMINABLE_FROM_RECORD` states. The proof does not guess those values. `psutil` and direct Windows `GetProcessMemoryInfo` instrumentation remain possible future choices when a real experiment justifies process-memory measurement.

## Current limitations

- Only fixture-specific exact JSON and explicit-abstention assessors exist.
- There is no LLM judge, learned grader, or natural-language heuristic.
- Adapter invocation duration is measured; process memory, GPU, and VRAM are not.
- A caught individual adapter failure is recorded inside an otherwise completed experiment. No new top-level `RUNNING`, `FAILED`, or `ABSTAINED` lifecycle semantics are decided here.
- Normal newly generated output remains local and ignored; the promoted completed proof includes its exact cited raw evidence.
- This proof makes no aggregate score and grants no standing, trust, arbitration, corroboration, or architectural authority.

## Run

From the repository root on Windows:

```powershell
.\.venv\Scripts\python.exe src\run_synthetic_harness.py
```

The default output is `experiments/synthetic-harness-proof-v1/outputs/latest/` and is ignored by Git. Use `--output-dir PATH` to select another generated-output directory.

Run the focused tests with:

```powershell
.\.venv\Scripts\python.exe -m unittest tests.test_evaluation_harness -v
```

## External research provenance

Sources were inspected on 2026-08-08. No external code, task, case, or artifact was copied.

- [Inspect tasks](https://inspect.aisi.org.uk/tasks.html), [scoring](https://inspect.aisi.org.uk/scoring.html), and [evaluation logs](https://inspect.aisi.org.uk/eval-logs.html) informed the separation of adapter execution, raw sample output, scoring, and logs. Inspect was not adopted because its model/task ecosystem is unnecessary for this deterministic schema gate.
- [LM Evaluation Harness task guide](https://github.com/EleutherAI/lm-evaluation-harness/blob/main/docs/task_guide.md), [interface](https://github.com/EleutherAI/lm-evaluation-harness/blob/main/docs/interface.md), and [model guide](https://github.com/EleutherAI/lm-evaluation-harness/blob/main/docs/model_guide.md) informed the narrow adapter, versioned task configuration, repeat attempts, and per-sample output retention. The MIT-licensed framework was not adopted because Foundry has no real model backend in this phase and its broader dependency surface would not improve the synthetic proof.
- [JSON Schema Draft 2020-12](https://json-schema.org/draft/2020-12) and [`jsonschema` validation documentation](https://python-jsonschema.readthedocs.io/en/stable/validate/) support validating existing governed schemas at boundaries. [`jsonschema` 4.26.0 provenance](https://pypi.org/project/jsonschema/) was verified; the already-declared package was moved from development-only to runtime classification because the harness imports it.
- [W3C PROV-O](https://www.w3.org/TR/prov-o/) informed explicit source, activity, output, and upstream derivation references.
- Python documentation for [`time.perf_counter_ns`](https://docs.python.org/3.12/library/time.html), [`hashlib.file_digest`](https://docs.python.org/3/library/hashlib.html), and [`platform`](https://docs.python.org/3.12/library/platform.html) informed measured duration, artifact hashing, and honest environment reporting.
- [Microsoft `GetProcessMemoryInfo`](https://learn.microsoft.com/windows/win32/api/psapi/nf-psapi-getprocessmemoryinfo) and [psutil process-memory documentation](https://psutil.readthedocs.io/stable/#psutil.Process.memory_info) were inspected as Windows measurement options. Neither was used because memory measurement is optional for this synthetic gate and does not justify native interop or a new package yet.
