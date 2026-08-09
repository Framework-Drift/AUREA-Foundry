# Weak local anchor selection and acquisition

## Record identity and boundary

- Lane: `CAPABILITY_ACQUISITION`
- Decision date: 2026-08-08 (America/Chicago)
- Capability ID: `CAP-QWEN3-0.6B-GGUF-Q8-0-001`
- Experimental role: `WEAK_LOCAL_ANCHOR`
- Selection question: Which deliberately sub-1B instruction-capable local model provides a reproducible, license-clear contrast with Qwen3-4B while minimizing unrelated family and runtime differences?

The role is an experimental comparison role only. It does not mean low trust, low weight, rejection, admission, architectural authority, or measured inferiority. Acquisition establishes identity and provenance, not quality or standing. No benchmark was used as a standing score, and no Foundry case was executed.

## Evidence labels

- **SOURCE-DERIVED** facts come from the cited publisher repositories, exact model cards, licenses, and immutable registry metadata inspected on 2026-08-08.
- **OBSERVED** facts come from the completed local download, byte count, SHA-256, Git-ignore check, and non-inference runtime identity/device checks.
- **INFERENCE/PROPOSAL** labels are feasibility or experimental-design reasoning that has not been measured.

## Current candidate survey

Artifact identities and sizes below are exact Hugging Face registry metadata at the stated revisions. Compatibility and hardware burden are not benchmark results.

| Candidate | Publisher, immutable repository identity, parameters, instruction status | License and quantization provenance | Local format/artifact surface | Compatibility and hardware reasoning | Decision |
| --- | --- | --- | --- | --- | --- |
| Qwen3-0.6B | Qwen; `Qwen/Qwen3-0.6B-GGUF` at `23749fefcc72300e3a2ad315e1317431b06b590a`; 0.6B; publisher describes instruction following, dialogue, and thinking/non-thinking modes. | Apache-2.0 at the exact revision. Publisher-controlled official GGUF derived from declared base model `Qwen/Qwen3-0.6B`. | One Q8_0 GGUF: `Qwen3-0.6B-Q8_0.gguf`, 639,446,688 bytes. | Publisher documents current `llama.cpp`. **INFERENCE:** the small single-file artifact should be practical on Windows/RX 7600/16 GB at an approximately 4K starting context, but actual load/resource use is untested. | **Selected.** It is materially smaller than Qwen3-4B while preserving family, chat-template, reasoning-mode, and likely runtime concerns, giving a useful capacity contrast with fewer unrelated stack changes. |
| SmolLM2-360M-Instruct | Hugging FaceTB; `HuggingFaceTB/SmolLM2-360M-Instruct-GGUF` at `593b5a2e04c8f3e4ee880263f93e0bd2901ad47f`; 360M; instruct model. | Apache-2.0 metadata. The artifact is hosted under the publisher organization, but its exact card attributes conversion to `ngxson` through `ggml-org/gguf-my-repo`; conversion provenance is therefore not purely publisher-originated. | One Q8_0 GGUF, 386,404,992 bytes. Card includes llama.cpp commands. | **INFERENCE:** lowest storage/memory burden surveyed and plausible on Windows llama.cpp. | Not selected because its different family and attributed third-party conversion add experimental differences that the official same-family Qwen anchor avoids. This is not a quality judgment. |
| TinyLlama-1.1B-Chat-v1.0 | TinyLlama; `TinyLlama/TinyLlama-1.1B-Chat-v1.0` at `fe8a4ea1ffedaf415f4da2f062534de366a451e6`; 1.1B; chat fine-tune using a Zephyr-style recipe/template. | Apache-2.0. Official repository has no GGUF; practical GGUF use would add a third-party conversion. | Official `model.safetensors` is 2,200,119,864 bytes; no publisher-controlled quantized GGUF in the inspected repository. | The card describes Llama-compatible architecture. **INFERENCE:** locally plausible, but heavier and would change either the runtime packaging or conversion-provenance surface. | Not selected because it is above the preferred capacity range and lacks an official GGUF in the publisher repository. |
| Gemma 3 1B IT | Google; `google/gemma-3-1b-it` at `dcc83ea841ab6100d6b47a070329e1ba4cf78752`; approximately 1B; instruction-tuned. | Gemma license; access is manually gated. Official repository has no GGUF, so a practical llama.cpp quantization would be third-party. | Official `model.safetensors` is 1,999,811,208 bytes; no publisher-controlled GGUF in the inspected repository. | **INFERENCE:** size is locally plausible, but gating, different terms, and an additional conversion boundary make acquisition less direct. | Not selected because the official artifact is gated, differently licensed, and not GGUF. |

This survey selects an intentionally useful contrast, not the strongest small model.

## Frozen selected identity

- Publisher/owner: Qwen
- Repository: `Qwen/Qwen3-0.6B-GGUF`
- Immutable revision: `23749fefcc72300e3a2ad315e1317431b06b590a`
- Source model/family: the exact card declares `Qwen/Qwen3-0.6B` as the base model; Qwen3 family
- Model card: exact-revision `README.md`, 6,236 bytes, SHA-256 `44adabae2153c3a7bb741b86fbffd48736bc95118831935fdfc4d3cc1854f2f5`
- Artifact: `Qwen3-0.6B-Q8_0.gguf`
- Format/quantization: GGUF / Q8_0
- Exact upstream byte size: 639,446,688
- Exact upstream Git LFS SHA-256: `9465e63a22add5354d9bb4b99e90117043c7124007664907259bd16d043bb031`
- License: Apache-2.0; exact-revision license is 11,544 bytes with SHA-256 `5de36594c10839788a8c589443a8ef9d8b8d17c65a1b5807206ae037fc36c6bd`
- Immutable acquisition URL: <https://huggingface.co/Qwen/Qwen3-0.6B-GGUF/resolve/23749fefcc72300e3a2ad315e1317431b06b590a/Qwen3-0.6B-Q8_0.gguf>
- Local Vault location: `vault/models/qwen3-0.6b-gguf/23749fefcc72300e3a2ad315e1317431b06b590a/Qwen3-0.6B-Q8_0.gguf`

## Acquisition observation

The artifact was downloaded once from the immutable URL. **OBSERVED:** the completed local file is exactly 639,446,688 bytes and has SHA-256 `9465e63a22add5354d9bb4b99e90117043c7124007664907259bd16d043bb031`, exactly matching the upstream LFS pointer. The location is ignored by Git and the payload is not tracked.

No failed transfer or identity mismatch occurred. No alternative artifact was downloaded.

## Runtime relationship and hardware sanity

The existing portable `llama.cpp` Windows Vulkan runtime remains pinned to release `b10330`, source commit `687e7789271ec1276e3470f158428e11a4f80b6f`. The selected model card is **SOURCE-DERIVED** evidence for llama.cpp use. The official GGUF and small footprint make reuse **INFERRED** plausible.

The non-inference checks in `runtime-relationship.v1.json` independently re-observed the exact runtime build and RX 7600 as `Vulkan0` without supplying a model. Actual Qwen3-0.6B loading, compatibility, stability, RAM, VRAM, latency, approximately 4K context behavior, and output behavior remain `NOT_TESTED`.

For the known Ryzen 5 7600, RX 7600 8 GB, 16 GB RAM, Windows, and one-model-at-a-time baseline, the 639 MB artifact is an obviously bounded acquisition and materially smaller than the existing 2.50 GB Qwen3-4B artifact. That is feasibility reasoning only; no exact resource use is inferred.

## Primary sources inspected

- Selected repository API with exact blobs: <https://huggingface.co/api/models/Qwen/Qwen3-0.6B-GGUF?blobs=true>
- Selected exact model card: <https://huggingface.co/Qwen/Qwen3-0.6B-GGUF/blob/23749fefcc72300e3a2ad315e1317431b06b590a/README.md>
- Selected exact LFS pointer: <https://huggingface.co/Qwen/Qwen3-0.6B-GGUF/raw/23749fefcc72300e3a2ad315e1317431b06b590a/Qwen3-0.6B-Q8_0.gguf>
- Selected exact license: <https://huggingface.co/Qwen/Qwen3-0.6B-GGUF/blob/23749fefcc72300e3a2ad315e1317431b06b590a/LICENSE>
- SmolLM2 official-organization GGUF API/card: <https://huggingface.co/api/models/HuggingFaceTB/SmolLM2-360M-Instruct-GGUF?blobs=true> and <https://huggingface.co/HuggingFaceTB/SmolLM2-360M-Instruct-GGUF/blob/593b5a2e04c8f3e4ee880263f93e0bd2901ad47f/README.md>
- TinyLlama official API/card: <https://huggingface.co/api/models/TinyLlama/TinyLlama-1.1B-Chat-v1.0?blobs=true> and <https://huggingface.co/TinyLlama/TinyLlama-1.1B-Chat-v1.0/blob/fe8a4ea1ffedaf415f4da2f062534de366a451e6/README.md>
- Gemma official API/gated card: <https://huggingface.co/api/models/google/gemma-3-1b-it?blobs=true> and <https://huggingface.co/google/gemma-3-1b-it/tree/dcc83ea841ab6100d6b47a070329e1ba4cf78752>

## Unresolved limits

- Deliberately weak is a proposed experimental role based on parameter scale, not a capability measurement.
- Model/runtime compatibility remains `NOT_TESTED`; runtime enumeration is not model validation.
- No prompt, sampling, seed, decoding, server, or experiment contract has been selected for this model.
- No seed case, metamorphic case, corpus case, or candidate prompt has been executed.
- No inference, normalization, constrained decoding, dossier work, AUREA ingress/egress, standing, trust, corroboration, or arbitration export is authorized.
