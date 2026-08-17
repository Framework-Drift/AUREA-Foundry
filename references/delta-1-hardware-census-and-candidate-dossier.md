# DELTA-1 Hardware Census, Candidate Dossier, and Recommendation

**Lane:** `CAPABILITY_ACQUISITION` (census, enumeration, recommendation)
**Unit:** `DELTA-1 — candidate census, dossier, and the wrapper probe`
**Date:** 2026-08-17
**Baseline:** `9799d56` (DELTA-0 blocker recorded; suite 287 green)
**Authorization:** hundred-tenth entry (PATH v136), NEXT_ARC_GROUNDING.md DELTA-1;
LOCAL-LARGEST-FIRST is ruled
**Result:** `CENSUS AND ENUMERATION COMPLETE — ONE CANDIDATE RECOMMENDED`

This record is the census and the enumeration. It grants no standing, trust,
arbitration weight, or authority, and it answers no capability question. The
wrapper probe authorized by DELTA-1 section 3 is recorded separately in its own
commit.

## Evidence labels

Following the precedent set by
`vault/capabilities/CAP-QWEN3-4B-GGUF-Q4-K-M-001/SELECTION_AND_ACQUISITION.md`:

- **OBSERVED** — local execution, file, device, or durable-record inspection on
  2026-08-17.
- **SOURCE-DERIVED** — immutable registry metadata and publisher configuration
  read on 2026-08-17.
- **INFERENCE** — arithmetic over OBSERVED and SOURCE-DERIVED facts. Every
  inference below is marked, and none is reported as a measurement.

No public benchmark result was converted into trust, standing, or a selection
score. No corpus case was read, run, or used.

---

## 1. The hardware census

### 1.1 The serving path identifies itself — OBSERVED

```
$ ./vault/runtime_packages/llama.cpp/b10330/extracted/llama-server.exe --version
version: 10330 (687e77892)
built with Clang 20.1.8 for Windows x86_64
```

This is byte-for-byte the pair of fragments the frozen protocol's
`runtime.entrypoint.required_version_fragments` demands, so the census was taken
against the same serving binary the accepted runs used — not a rebuild.

### 1.2 The device the frozen path is pinned to — OBSERVED

```
$ ./vault/runtime_packages/llama.cpp/b10330/extracted/llama-server.exe --list-devices
Available devices:
  Vulkan0: AMD Radeon RX 7600 (8176 MiB, 7362 MiB free)
  Vulkan1: AMD Radeon(TM) Graphics (7995 MiB, 7596 MiB free)
```

`Vulkan0: AMD Radeon RX 7600` is exactly the frozen
`startup_guard.device_preflight.required_mapping`. **Vulkan1 is not available to
the frozen serving path**: the arguments pin `--device Vulkan0`, `--main-gpu 0`,
and `--split-mode none`, so the integrated adapter's 7,995 MiB cannot be
recruited and does not enter any arithmetic below. The usable accelerator budget
is one 8,176 MiB device reporting 7,362 MiB free.

Per the frozen `dynamic_memory_note`, the free figure is observed dynamic state,
not device identity. It is the figure `--gpu-layers auto` actually reads, so it
is the operative one.

### 1.3 The host — OBSERVED

```
$ Get-CimInstance Win32_ComputerSystem / Win32_OperatingSystem / Win32_Processor
CPU: AMD Ryzen 5 7600 6-Core Processor  cores=6  threads=12
TotalPhysicalMemory        16,231,858,176 bytes
TotalVisibleMemorySize     15,851,424 KB   (15,480 MiB / 15.12 GiB)
OS                         Microsoft Windows 11 Home 10.0.26200
```

The frozen `--threads 6 --threads-batch 12` matches this part exactly; the CPU is
not a variable in this pass.

```
$ Get-Counter '\Memory\Available MBytes','\Memory\Committed Bytes','\Memory\Commit Limit'
Available MBytes      3,246
Committed Bytes       20,199,567,360   (18.81 GiB)
Commit Limit          22,025,588,736   (20.51 GiB)
```

**The machine was heavily loaded when censused** — six VS Code processes, three
ChatGPT processes, two Claude processes, and Defender, with Memory Compression
already at 1,000 MB. Available memory 3,246 MB and commit headroom 1.70 GiB are
therefore the *loaded-state* figures, not the machine's ceiling. Both bands are
reported below, because which one governs is a real precondition on any run, not
a rounding detail.

```
$ df -h /c
C:  931G size  290G used  642G avail
```

Disk is not a constraint for any candidate considered.

### 1.4 The serving path's MEASURED headroom — OBSERVED

This is the part that is evidence rather than specification. It is read from the
durable records of the accepted runs, all 15 recorded server lifetimes:

| | value |
|---|---|
| model | `Qwen3-4B-Q4_K_M.gguf`, 2,497,280,256 B = 2,381.6 MiB |
| offload | fully GPU-resident on Vulkan0 |
| peak working set | 2,509–2,596 MiB (max 2,721,976,320 B) |
| peak private usage | 3,172–3,252 MiB (max 3,410,042,880 B) |
| startup, process-start to first `/health` ready | **3.027 s** (`startup_duration_ns: 3027245100`) |
| model load, `loading model` → `model loaded` | **1.43 s** |
| prompt eval | **1,050 tok/s** at 277-token prompts |
| generation | **87–93 tok/s** |

Two derived ratios, used as the calibration for every candidate below:

- **peak private ÷ weights = 1.366**, i.e. the host committed 870 MiB *above* a
  full weights-sized allocation even though every layer lived on the GPU. The
  Vulkan path on this build stages weights through host memory; the host cost of
  a model is therefore not zero just because it is offloaded.
- **peak working set ÷ weights = 1.090**.

The headroom against the frozen budgets is enormous, and this reframes what
"fits" means:

| frozen budget | measured 4B | headroom |
|---|---|---|
| `server_startup_seconds: 180` | 3.03 s | **59×** |
| `per_case_seconds: 120` | ≈3.0 s at the 256-token cap and 93 tok/s | **≈40×** |

**Time is not the binding constraint on this machine. Memory is.** A candidate
running an order of magnitude slower than the incumbent still clears both frozen
timeouts. A candidate that does not fit in memory fails at load.

---

## 2. The candidate enumeration

### 2.1 The acquisition standard applied

The precedent record is explicit and was followed rather than reinvented. It
rejected SmolLM3-3B because its GGUF was published by the runtime organization
rather than the model publisher; rejected Phi-4-mini because its practical GGUF
was a third-party conversion; and excluded Gemma 3 before the finalist set
because its artifact is gated. Applying the same standard here:

- **publisher-controlled GGUF only.** This excludes every `unsloth/*`,
  `bartowski/*`, and `lmstudio-community/*` repackaging.
- **non-gated.** `google/gemma-3-12b-it-qat-q4_0-gguf` was inspected and is
  `gated: manual` — SOURCE-DERIVED — and is excluded exactly as Gemma 3 4B was.
- **license-clear, instruction-post-trained, text-only.**

**A consequence worth naming, because it decides the answer below:** Qwen has
published no official GGUF for the 2507 `-Instruct` refreshes. The complete set of
official `Qwen/*-GGUF` text repositories was enumerated
(`https://huggingface.co/api/models?author=Qwen&filter=gguf&limit=100`) and
contains `Qwen3-0.6B`, `Qwen3-1.7B`, `Qwen3-4B`, `Qwen3-8B`, `Qwen3-14B`,
`Qwen3-30B-A3B`, `Qwen3-32B`, `Qwen3-235B-A22B`, plus VL/Embedding/Coder lines
outside this text-only scope. `Qwen3-30B-A3B-Instruct-2507-GGUF` exists only as
third-party repackaging and is therefore out of standard, not merely
unattractive.

One further compatibility fact, SOURCE-DERIVED: the frozen
`runtime.thinking_controls` place a literal `/no_think` in the system text and
after every user message. That control is a Qwen3 hybrid-model feature. The
original Qwen3 line (April–May 2025) is hybrid and honours it; the 2507 refreshes
are non-hybrid and would take `/no_think` as inert prose. Staying in the hybrid
line keeps the frozen interface meaningful rather than decorative.

### 2.2 The table

Parameter counts, layer counts, and KV geometry are SOURCE-DERIVED from each
publisher `config.json`. Artifact sizes and SHA-256 digests are SOURCE-DERIVED
from the Hugging Face registry API at the pinned revisions. All are Apache-2.0,
non-gated, text-only, 40,960-token native context (the frozen path uses 4,096).

| Candidate | Repo @ revision | Q4_K_M file | Bytes | SHA-256 (published LFS oid) | Params | Layers × KV-heads |
|---|---|---|---|---|---|---|
| Qwen3-4B *(incumbent)* | `Qwen/Qwen3-4B-GGUF` @ `bc640142…` | `Qwen3-4B-Q4_K_M.gguf` | 2,497,280,256 | `7485fe6f…8534fdf5` | 4.0B dense | 36 × 8 |
| Qwen3-8B | `Qwen/Qwen3-8B-GGUF` @ `7c41481f57cb95916b40956ab2f0b139b296d974` | `Qwen3-8B-Q4_K_M.gguf` | 5,027,783,488 | `d98cdcbd03e17ce47681435b5150e34c1417f50b5c0019dd560e4882c5745785` | 8.2B dense | 36 × 8 |
| **Qwen3-14B** | `Qwen/Qwen3-14B-GGUF` @ `530227a7d994db8eca5ab5ced2fb692b614357fd` | `Qwen3-14B-Q4_K_M.gguf` | 9,001,752,960 | `500a8806e85ee9c83f3ae08420295592451379b4f8cf2d0f41c15dffeb6b81f0` | 14.8B dense | 40 × 8 |
| Qwen3-30B-A3B | `Qwen/Qwen3-30B-A3B-GGUF` @ `e4d4bafdfb96a411a163846265362aceb0b9c63a` | `Qwen3-30B-A3B-Q4_K_M.gguf` | 18,556,685,824 | `0d003f6662faee786ed5da3e31b29c978de5ae5d275c8794c606a7f3c01aa8f5` | 30.5B MoE / 3.3B active | 48 × 4 |
| Qwen3-32B | `Qwen/Qwen3-32B-GGUF` @ `938a7432affaec9157f883a87164e2646ae17555` | `Qwen3-32B-Q4_K_M.gguf` | 19,762,149,024 | `efd971561896866f0e910cce52761ca77b1b138090c7f15fe284676d57d1f689` | 32.8B dense | 64 × 8 |

Q4_K_M is named for every row because it is the smallest quantization the
publisher ships for these models and because it is the incumbent's quantization —
holding it fixed keeps quantization from becoming a second uncontrolled variable
between the incumbent and its successor.

**Quality loss of Q4_K_M, stated rather than assumed:** it is a mixed 4-bit
K-quant that keeps a subset of tensors (notably attention `V` and the feed-forward
`down` projections) at 6 bits. The Foundry has never measured its effect. The
prior acquisition recorded that same limit verbatim — "the effect of Q4_K_M
quantization on the evaluation question is unknown until measured" — and it is
still unmeasured today. What *is* established, OBSERVED, is that the accepted runs
executed at this quantization without a single extraction or truncation failure,
so the quantization is not a barrier to the interface. Nothing here claims it is
lossless, and no capability comparison across quantizations is asserted.

### 2.3 The fit arithmetic — INFERENCE over the census

KV cache at the frozen 4,096 context, f16, one slot:
`2 (K,V) × layers × kv_heads × head_dim × 2 bytes × 4096`.
Compute buffer estimated at 400 MiB pending the probe's own measurement.
Weights on GPU limited by the OBSERVED 7,362 MiB free on Vulkan0.
Host requirement = host-resident weights + the OBSERVED 870 MiB staging overhead.

| Candidate | Weights | KV@4096 | VRAM need if resident | Layers on GPU | Host-resident weights | Steady-state host | Verdict |
|---|---|---|---|---|---|---|---|
| Qwen3-4B | 2,382 MiB | 576 MiB | 3,358 MiB | 36/36 | 0 | 3.18 GiB | fully resident, 4,004 MiB spare |
| Qwen3-8B | 4,795 MiB | 576 MiB | 5,771 MiB | 36/36 | 0 | 5.53 GiB | **fully resident, 1,591 MiB spare** |
| **Qwen3-14B** | 8,585 MiB | 640 MiB | 9,625 MiB | **29/40** | 2,361 MiB | **3.16 GiB** | **partial offload — fits** |
| Qwen3-30B-A3B | 17,697 MiB | 384 MiB | 18,481 MiB | 17/48 | 11,429 MiB | **12.01 GiB** | does not honestly fit |
| Qwen3-32B | 18,847 MiB | 1,024 MiB | 20,271 MiB | 20/64 | 12,957 MiB | **13.50 GiB** | does not fit |

Two consequences of the measured 1.366 staging ratio, both INFERENCE, both
stated because they are the real risk on this machine:

1. **Transient load peak.** The 4B's private usage equalled its full weights plus
   870 MiB *while fully offloaded*, so the host stages the GPU-bound tensors too.
   Qwen3-14B's peak host commit during load may therefore approach
   8,585 + 870 ≈ **9,455 MiB (9.2 GiB)** before settling to the ≈3.16 GiB
   steady state. Against a 15.12 GiB machine and a 20.51 GiB commit limit that is
   comfortable **only on a quiet machine**. At the loaded state censused in §1.3
   — 3,246 MB available, 1.70 GiB commit headroom — it would not load.
2. **The 30B tier is excluded by memory, not by preference.** Qwen3-30B-A3B needs
   ≈12.0 GiB of host-resident weights out of 15.12 GiB physical, before Windows,
   Defender, and the staging overhead. That is not a margin; it is the whole
   machine with the operating system evicted. Its MoE routing (3.3B active of
   30.5B) would keep it *fast* enough for the frozen timeouts if it loaded — the
   exclusion is purely that it cannot be resident. And because the publisher ships
   no quantization below Q4_K_M for that model, there is no in-standard smaller
   artifact to retreat to: going to a third-party Q3 or IQ4 repack would abandon
   the publisher-controlled-artifact rule that this repository's own acquisition
   precedent used to reject two candidates.

### 2.4 The recommendation

**Qwen3-14B, `Qwen/Qwen3-14B-GGUF` @ `530227a7d994db8eca5ab5ced2fb692b614357fd`,
file `Qwen3-14B-Q4_K_M.gguf`, 9,001,752,960 bytes, published SHA-256
`500a8806e85ee9c83f3ae08420295592451379b4f8cf2d0f41c15dffeb6b81f0`,
Apache-2.0.**

The arithmetic that picks it, in order:

1. **Largest-that-fits is ruled, and 14B is the largest that fits.** The two
   larger in-standard candidates need 12.0 GiB and 13.5 GiB of host-resident
   weights against 15.12 GiB of physical memory. 14B needs 3.16 GiB steady-state.
   The gap between "fits with room" and "needs the entire machine" falls between
   14B and 30B-A3B, and it is not close — a factor of 3.8 in host requirement.
2. **It is meaningfully larger than the incumbent.** 14.8B against 4.0B is
   **3.7× the parameters** and 3.6× the artifact bytes. This clears the DELTA-1
   section 5 STOP by a wide margin; the ceiling here is not the hardware.
3. **Partial offload is affordable because time is not the constraint.** 29 of 40
   layers on Vulkan0 leaves 11 on CPU. Against 59× startup headroom and ≈40×
   per-case headroom measured on the incumbent, the frozen budgets absorb a large
   slowdown. INFERENCE, to be confirmed or refuted by the probe.
4. **It changes one variable.** Same publisher, same official GGUF line, same
   Q4_K_M quantization, same hybrid `/no_think` control surface, same Apache-2.0,
   same 40,960 native context. The successor differs from the incumbent in
   parameter count and nothing else that the frozen interface can see.

**Not within noise of the runner-up.** Qwen3-8B fits fully resident with 1,591 MiB
of VRAM to spare and is the strictly safer choice, but it is 8.2B against 14.8B —
a 1.8× parameter gap. Under a ruled largest-first posture that is a real
concession, and the census shows it is not a required one. Qwen3-8B is named here
as the explicit fallback if the probe shows Qwen3-14B cannot load or cannot serve
within the frozen budgets; that fallback would be a new pass, not a retry.

### 2.5 Acquisition — this pass

**Stated call:** the artifact acquisition rides this pass rather than DELTA-2's,
because DELTA-1 section 3 requires the probe to run after the recommended
candidate's digest is recorded, and the probe is authorized here. Method follows
the precedent exactly: direct HTTPS download from the immutable revision with
`curl.exe -L --fail --retry 3`, then exact byte-size and SHA-256 comparison
against the published upstream LFS digest. Local storage follows the precedent's
shape, `vault/models/qwen3-14b-gguf/<revision>/<filename>`, which is gitignored;
no model bytes enter the repository. Only the recommended candidate was
downloaded — no other candidate's weights were fetched, and enumeration used
registry metadata alone.

The acquisition result and its verified local digest are recorded with the probe,
in the probe's own commit, because a digest recorded before verification would be
a claim rather than a measurement.

---

## 3. Standing and limits

- Nothing measured here is a capability conclusion. No corpus case was read or
  run; no assessment, trap, or expectation surface was touched.
- Selection and acquisition grant no AUREA standing, trust, arbitration weight,
  corroboration weight, or integration authority.
- Every fit verdict in §2.3 is INFERENCE over the census. The probe measures the
  recommended candidate only; the other rows stay arithmetic and are labelled as
  such.
- The 870 MiB staging overhead and the 1.366 ratio are derived from one model at
  one size, fully resident. Their extrapolation to a partially offloaded model of
  3.6× the size is an inference, and the probe's own records supersede it.
- The census reflects a heavily loaded machine. A run of the recommended
  candidate requires a quieter host than the one censused in §1.3; that
  precondition is a fact about this hardware, and it is recorded rather than
  assumed away.
- `references/delta-0-records-root-seam-blocker.md` is unresolved. The
  records-root seam did not land, so per DELTA-1 section 4 the probe's records
  land under a probe-scoped path stated in the probe record rather than under a
  derived experiment tree.
