# First generative capability selection and acquisition

## Record identity

- Lane: `CAPABILITY_ACQUISITION`
- Decision date: 2026-08-08
- Capability ID: `CAP-QWEN3-4B-GGUF-Q4-K-M-001`
- Evaluation question for the later pilot: Can a small local generative model on the current Windows/AMD hardware produce useful candidate outputs while preserving uncertainty/abstention behavior, structured-output discipline, and generative `PREDICTED` derivation standing at practical local resource cost?

This record preserves the selection path. Selection and acquisition do not answer the evaluation question and grant no standing, trust, arbitration weight, corroboration weight, or authority.

## Evidence labels

- **SOURCE-DERIVED** facts below come from the linked publisher/model/runtime sources and immutable registry metadata inspected on 2026-08-08.
- **OBSERVED** facts come from local file, hash, archive, executable, and device-enumeration checks.
- **INFERENCE** labels identify feasibility judgments that Phase 5 has not measured.

No public benchmark result was converted into trust, standing, or a selection score. The accepted Foundry corpus was not run or used for prompt tuning.

## Selection criteria

The first candidate needed a directly downloadable, license-clear, instruction-post-trained text model; an exact quantized artifact practical for one-at-a-time use on 8 GB VRAM and 16 GB RAM; a reproducible command-line runtime with raw-text access and controllable context, temperature, seed, and GPU offload; and the smallest reasonable provenance/runtime surface for the first pilot.

## Serious finalists

Artifact sizes and revisions are exact Hugging Face registry metadata. Hardware feasibility is an inference from artifact size and the governed hardware baseline, not a measured load result.

| Candidate | Exact identity and architecture | Formats / representative artifact | Context | License | Windows/RX 7600 and runtime assessment | Decision |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen3-4B | `Qwen/Qwen3-4B-GGUF` at `bc640142c66e1fdd12af0bd68f40445458f3869b`; Qwen; 4.0B-parameter dense causal language model, 36 layers, GQA | Official GGUF: Q4_K_M, Q5_0, Q5_K_M, Q6_K, Q8_0. `Qwen3-4B-Q4_K_M.gguf` is 2,497,280,256 bytes. | 32,768 native; publisher documents YaRN use up to 131,072. Foundry starts at 4,096. | Apache-2.0 | Publisher documents current `llama.cpp` use. **INFERENCE:** Q4 weights plus a 4K cache should be practical within the target memory, subject to Phase 5 measurement. Jinja chat handling and thinking/non-thinking behavior require an explicit pilot prompt contract. | **Selected.** Exact official quantization, straightforward text-only artifact, license clarity, and modest size provide the cleanest first acquisition. |
| SmolLM3-3B | `ggml-org/SmolLM3-3B-GGUF` at `4965cb60b150737b68a0408c36aeefb65078f894`; original publisher Hugging FaceTB, GGUF publisher ggml-org; 3B decoder-only transformer with GQA and NoRoPE | GGUF Q4_K_M, Q8_0, F16. `SmolLM3-Q4_K_M.gguf` is 1,915,305,312 bytes. | Trained at 64K; card states up to 128K with YaRN. | Apache-2.0 metadata | Card documents `llama.cpp`; thinking requires Jinja. **INFERENCE:** smallest memory burden of the finalists and likely practical locally. | Rejected for the first acquisition because the quantized artifact is maintained by the runtime organization rather than the original model publisher, while the selected official Qwen artifact remains comfortably bounded. This is not a capability-quality judgment. |
| Ministral 3 3B Instruct 2512 | `mistralai/Ministral-3-3B-Instruct-2512-GGUF` at `eb599d408350ea2bb60452cb86be7c7b2fc28227`; Mistral AI; 3.4B language model plus 0.4B vision encoder, `mistral3` | Official GGUF Q4_K_M, Q5_K_M, Q8_0, BF16, plus separate BF16 vision projector. `Ministral-3-3B-Instruct-2512-Q4_K_M.gguf` is 2,147,023,008 bytes. | 256K stated. | Apache-2.0 | Publisher documents `llama.cpp` and edge deployment. **INFERENCE:** Q4 text use should fit. The newer multimodal architecture and unused vision component add a support surface that the first text-only pilot does not need. | Rejected for this first pass to avoid making a newer multimodal/runtime path part of the initial measurement instrument. It remains a plausible later candidate. |
| Phi-4-mini-instruct | Original `microsoft/Phi-4-mini-instruct`; serious GGUF considered at `bartowski/microsoft_Phi-4-mini-instruct-GGUF` revision `7ff82c2aaa4dde30121698a973765f39be5288c0`; Microsoft 3.8B dense decoder-only transformer, third-party GGUF conversion | Third-party GGUF IQ2 through Q8. `microsoft_Phi-4-mini-instruct-Q4_K_M.gguf` is 2,491,874,688 bytes. Original artifact is BF16 safetensors. | 128K stated. | Original model: MIT. The inspected GGUF repository does not provide the same clean publisher-controlled artifact provenance as the selected model. | Original Transformers route names PyTorch, Transformers, Accelerate, Flash Attention, and NVIDIA-tested hardware; the GGUF conversion offers the smaller `llama.cpp` path. **INFERENCE:** Q4 likely fits, but the conversion boundary and large tokenizer/runtime history increase first-pass uncertainty. | Rejected because the practical artifact is third-party rather than a Microsoft-published GGUF and would require a less direct license/conversion provenance chain. |

Gemma 3 4B IT was inspected but excluded before the finalist set because its Hugging Face artifact is gated behind acceptance of Google’s Gemma terms and its multimodal path adds complexity unnecessary for this first text-only acquisition.

## Selected capability and artifact

- Model: Qwen3-4B
- Publisher: Qwen
- Registry repository: `Qwen/Qwen3-4B-GGUF`
- Immutable repository revision: `bc640142c66e1fdd12af0bd68f40445458f3869b`
- Filename: `Qwen3-4B-Q4_K_M.gguf`
- Format / quantization: GGUF / Q4_K_M
- Exact size: 2,497,280,256 bytes
- Upstream LFS SHA-256: `7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5`
- License: Apache-2.0
- Local storage: `vault/models/qwen3-4b-gguf/bc640142c66e1fdd12af0bd68f40445458f3869b/Qwen3-4B-Q4_K_M.gguf`

The schema-valid manifest beside this file records the acquisition timestamp, immutable source, local SHA-256, license source, and storage location.

## Runtime decision

Selected runtime: portable `llama.cpp` release `b10330`, source commit `687e7789271ec1276e3470f158428e11a4f80b6f`, Windows x64 Vulkan release asset `llama-b10330-bin-win-vulkan-x64.zip`.

Why it was selected:

- the upstream project publishes an exact portable Windows Vulkan archive;
- the selected model card documents `llama.cpp` use;
- it requires no persistent server or Python model stack;
- `llama-cli` exposes a direct model path and raw terminal output;
- the acquired CLI verifies controls for context, CPU threads, temperature, seed, GPU layers/devices, Jinja chat templates, and reasoning budget;
- local non-inference enumeration detects the discrete RX 7600 through Vulkan.

The runtime is a capability-specific support artifact, not a global Python dependency. It is recorded separately in `runtime-provenance.v1.json` because `capability-manifest.v1.schema.json` has no field that distinguishes a model artifact from a supporting runtime artifact. Adding the runtime archive to the model artifact list would blur that role boundary.

## Phase 5 interface preparation

Verified CLI surfaces, not yet an adapter or prompt contract:

- executable: `vault/runtime_packages/llama.cpp/b10330/extracted/llama-cli.exe`;
- model: `--model FNAME`;
- context: `--ctx-size N`;
- temperature: `--temp N`;
- seed: `--seed SEED`;
- GPU offload: `--gpu-layers N` or `auto`/`all`;
- device selection: `--device`, with the discrete adapter observed as `Vulkan0`;
- chat-template handling: `--jinja` / `--no-jinja`;
- reasoning control: `--reasoning-budget N`.

Intended starting controls for the later pilot are context 4096, concurrency 1, a recorded fixed seed, temperature 0, Jinja enabled, explicit `Vulkan0`, and GPU layers `auto`. Exact output-token limits, thinking/non-thinking instruction, system prompt, serialization, raw-output capture, and adapter contract remain Phase 5 decisions.

## Primary sources inspected

- Qwen official GGUF registry API and card at immutable revision: <https://huggingface.co/api/models/Qwen/Qwen3-4B-GGUF?blobs=true> and <https://huggingface.co/Qwen/Qwen3-4B-GGUF/blob/bc640142c66e1fdd12af0bd68f40445458f3869b/README.md>
- Qwen exact Apache-2.0 license source: <https://huggingface.co/Qwen/Qwen3-4B-GGUF/blob/bc640142c66e1fdd12af0bd68f40445458f3869b/LICENSE>
- SmolLM3 GGUF registry API and model card: <https://huggingface.co/api/models/ggml-org/SmolLM3-3B-GGUF?blobs=true> and <https://huggingface.co/ggml-org/SmolLM3-3B-GGUF/blob/4965cb60b150737b68a0408c36aeefb65078f894/README.md>
- Ministral official GGUF registry API and card: <https://huggingface.co/api/models/mistralai/Ministral-3-3B-Instruct-2512-GGUF?blobs=true> and <https://huggingface.co/mistralai/Ministral-3-3B-Instruct-2512-GGUF/blob/eb599d408350ea2bb60452cb86be7c7b2fc28227/README.md>
- Microsoft Phi-4-mini source card and third-party GGUF registry metadata: <https://huggingface.co/microsoft/Phi-4-mini-instruct> and <https://huggingface.co/api/models/bartowski/microsoft_Phi-4-mini-instruct-GGUF?blobs=true>
- Google Gemma 3 4B IT card and access terms surface: <https://huggingface.co/google/gemma-3-4b-it>
- `llama.cpp` latest-release API, exact release, build/Vulkan documentation, and MIT license: <https://api.github.com/repos/ggml-org/llama.cpp/releases/latest>, <https://github.com/ggml-org/llama.cpp/releases/tag/b10330>, <https://github.com/ggml-org/llama.cpp/blob/687e7789271ec1276e3470f158428e11a4f80b6f/docs/build.md>, and <https://github.com/ggml-org/llama.cpp/blob/687e7789271ec1276e3470f158428e11a4f80b6f/LICENSE>
- AMD RX 7000-series reference identifying RX 7600 as RDNA 3 with 8 GB GDDR6 and Vulkan API support: <https://www.amd.com/content/dam/amd/en/documents/partner-hub/radeon/amd-radeon-rx-7000-series-quick-reference-competitive.pdf>
- `llama.cpp` Vulkan discussion containing RX 7600-family observations was inspected as compatibility evidence, not as a Foundry measurement: <https://github.com/ggml-org/llama.cpp/discussions/10879>

No external source content or benchmark case was copied into the Foundry corpus.

## Unresolved risks and limits

- Model behavior, structured-output discipline, abstention, fabrication, repeatability, latency, RAM, VRAM, and output quality remain unmeasured.
- The model has not been loaded and no inference has been run in this phase.
- The effect of Q4_K_M quantization on the evaluation question is unknown until measured.
- Qwen3 supports thinking and non-thinking modes; Phase 5 must freeze that prompt/interface choice before corpus execution.
- `llama-cli --list-devices` proves this runtime can enumerate the RX 7600 through Vulkan; it does not prove model loading, full offload, stability, or performance.
- `llama.cpp` releases frequently. The pilot must use the acquired `b10330` artifact unless a new acquisition/revision is recorded.
- Acquisition grants no AUREA standing and creates no integration authority.
