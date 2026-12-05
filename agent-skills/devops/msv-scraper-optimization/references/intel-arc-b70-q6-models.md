# Intel Arc Pro B70 — Best 70B Models for Q6 Inference (DL380)

**Source:** Architecture analysis + IPEX-LLM optimization status, 2026-08-23

---

## Hardware Context

**Per DL380:** 2× Intel Arc Pro B70 32GB (Battlemage BMG-G31)
- 56 Xe cores, 448 XMX engines per GPU
- 64 GB aggregate VRAM, 1024 GB/s aggregate bandwidth
- Throttled: 150W-170W each (320-340W total)
- CPU: 2× E5-2670 v2 locked at 95W

---

## Quantization Sweet Spot (70B Models)

| Quant | VRAM (70B) | Quality | Est. Tok/s | Fits 64GB? |
|-------|------------|---------|------------|------------|
| **Q6_K** | 48 GB | **Best balance** | 18-22 | ✅ Yes (16GB headroom) |
| Q5_K_M | 43 GB | Minor loss | 22-26 | ✅ Yes |
| Q4_K_M | 38 GB | Noticeable | 25-30 | ✅ Yes |
| Q8_0 | 64 GB | Marginal gain | 12-15 | ✅ Tight |

**Decision: Q6_K only. No Q5/Q4/Q3 needed elsewhere.**

---

## Top 5 Models for 2×Arc B70 (64GB VRAM, Q6)

| Rank | Model | VRAM (Q6) | Why It Wins on Arc |
|------|-------|-----------|-------------------|
| **1** | **Nemotron-3-Ultra 70B Q6** | 48 GB | Your model — reasoning optimized, XMX BF16 native |
| **2** | **Llama-3.1 70B Instruct Q6** | 48 GB | Best open instruct, 128k ctx, IPEX-LLM optimized |
| **3** | **Qwen-2.5 72B Instruct Q6** | 49 GB | Strongest coding/math, 128k ctx, IPEX-LLM tuned |
| **4** | **DeepSeek-Coder-V2 70B Q6** | 48 GB | Best open code, benefits from XMX INT8/BF16 |
| **5** | **Command-R 70B Q6** | 48 GB | RAG-optimized, 128k ctx, good for lead enrichment |

---

## Models to Avoid

| Model | Reason |
|-------|--------|
| Command-R+ 104B | Q6 ~70GB → exceeds 64GB |
| Llama-3.1 405B | Impossible at any quant |
| Any FP16 70B | ~140GB VRAM |

---

## IPEX-LLM Optimization Status (2025)

| Model Family | Optimized? | Notes |
|--------------|------------|-------|
| Llama-3/3.1 | ✅ Full | Best support |
| Qwen-2/2.5 | ✅ Full | Strong |
| Nemotron | ✅ Compatible | Via llama.cpp SYCL |
| DeepSeek | ✅ Compatible | Via llama.cpp SYCL |
| Command-R | ⚠️ Partial | May need manual tuning |

---

## HuggingFace Repo IDs (GGUF Q6_K)

| Model | Repo |
|-------|------|
| Nemotron-3-Ultra 70B Q6 | `NVIDIA/Nemotron-3-Ultra-70B-GGUF` (look for q6_k) |
| Llama-3.1 70B Instruct Q6 | `bartowski/Meta-Llama-3.1-70B-Instruct-GGUF` (q6_k) |
| Qwen-2.5 72B Instruct Q6 | `bartowski/Qwen2.5-72B-Instruct-GGUF` (q6_k) |
| DeepSeek-Coder-V2 70B Q6 | `bartowski/DeepSeek-Coder-V2-Lite-Instruct-GGUF` (q6_k) |
| Command-R 70B Q6 | `bartowski/Command-R-70B-GGUF` (q6_k) |

---

## Expected Performance (2×B70, Q6_K)

| Model | Tok/s (est.) | Headroom |
|-------|--------------|----------|
| Nemotron-3-Ultra 70B Q6 | 18-22 | 16 GB |
| Llama-3.1 70B Instruct Q6 | 18-22 | 16 GB |
| Qwen-2.5 72B Instruct Q6 | 16-20 | 15 GB |
| DeepSeek-Coder-V2 70B Q6 | 18-22 | 16 GB |
| Command-R 70B Q6 | 18-22 | 16 GB |

**Headroom used for:** 32k+ context, KV cache, 2-3 LoRAs hot.

---

## Software Stack

| Component | Version/Config |
|-----------|----------------|
| llama.cpp | `-DGGML_SYCL=ON -DCMAKE_C_COMPILER=icx -DCMAKE_CXX_COMPILER=icpx` |
| Intel Compute Runtime | 24.04+ |
| IPEX-LLM | Latest (pinned to tested version) |
| SYCL Flags | `SYCL_PI_LEVEL_ZERO_USE_IMMEDIATE_COMMANDLISTS=1`, `SYCL_CACHE_PERSISTENT=1` |
| Tensor Split | `--split-mode row --tensor-split 1.0,1.0` |