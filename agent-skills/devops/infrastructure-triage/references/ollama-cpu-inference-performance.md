# Ollama Local Inference Performance on CPU-Only Hardware — Aug 2026

## Context

Attempted to use local Ollama models (glm4:9b, gemma4:12b, llama3.3:70b, qwen2.5:7b) as fallback for failing cron jobs. All models on K11-Alpha (AMD Ryzen 9 8945HS, 16 threads, no discrete GPU) exhibited **extremely slow inference** — 30+ seconds to generate a single token, timing out at 600s+ per request.

## Root Cause

**K11-Alpha has no GPU acceleration for Ollama.** The AMD Ryzen 9 8945HS has integrated Radeon 780M graphics, but:
- ROCm/HIP support for consumer APUs is limited/unstable
- `llama.cpp` via Ollama falls back to CPU-only inference
- 7B-70B parameter models at Q4 quantization require massive matrix multiplies on CPU
- Observed: ~1 token/second for 7B-12B models, ~0.1 tokens/sec for 70B model

## Observed Performance (Aug 22, 2026)

| Model | Parameters | Quantization | Context | Time for "hello" (10 tokens) | Status |
|-------|------------|--------------|---------|------------------------------|--------|
| qwen2.5:1.5b | 1.5B | Q4_K_M | 32K | ~30s | Usable but slow |
| qwen2.5:7b | 7.6B | Q4_K_M | 32K | ~60s+ | Timeout-prone |
| glm4:9b | 9.4B | Q4_0 | 32K | 60-120s | Timeout-prone |
| gemma4:12b | 11.9B | Q4_K_M | 262K | 120s+ | Timeout |
| llama3.3:70b | 70B | Q4_K_M | 131K | 300s+ | Timeout |

## Why Cron Jobs Fail

Hermes cron jobs have a **600s (10 min) hard timeout** per execution. Local Ollama inference on CPU exceeds this for any model >1.5B params. The cron job appears to "hang" and eventually times out with `TimeoutError: idle for 604s`.

## What Works

1. **OpenRouter free models** (Nemotron, GLM, Poolside) — cloud inference, sub-second latency
2. **qwen2.5:1.5b** on local Ollama — only model fast enough for cron job timeout
3. **External GPU nodes** (if available) — not currently in fleet

## What Doesn't Work

- Any Ollama model ≥7B params on K11-Alpha CPU → timeout
- Using local Ollama as primary fallback for cron jobs
- Expecting `num_predict: 2000` to complete in <60s on CPU

## Configuration Lesson

**Do NOT set Ollama models as primary fallback in `fallback_model.fallback_chain` for cron jobs.** The chain will try them first (since they're listed first), hit the 600s timeout, and the job will fail before ever reaching OpenRouter free models.

### Correct Fallback Order for Cron Jobs

```yaml
fallback_model:
  fallback_chain:
    # Cloud free models FIRST — reliable sub-second latency
    - model: nvidia/nemotron-3-ultra-550b-a55b:free
      provider: openrouter
    - model: nvidia/nemotron-3-super-120b-a12b:free
      provider: openrouter
    - model: z-ai/glm-5.2:free
      provider: openrouter
    - model: poolside/laguna-s-2.1:free
      provider: openrouter
    # Local Ollama LAST (only qwen2.5:1.5b might work)
    - model: qwen2.5:1.5b
      provider: custom
      base_url: http://localhost:11434/v1
  provider: openrouter
```

## Hardware Reality Check

| Node | GPU | Ollama Acceleration |
|------|-----|---------------------|
| K11-Alpha (this machine) | AMD Radeon 780M (integrated) | None — CPU only |
| Node-Zero (Hostinger VPS) | None | CPU only |
| DL380 Gen8 (planned) | Dual Intel Arc Pro B70 32GB / Dual A5000 | **Yes — vLLM/llama.cpp with ROCm/CUDA** |

**The DL380 Gen8 deployment with Arc Pro B70 / A5000 GPUs is the actual path to viable local inference.** Until then, cloud free models (OpenRouter) are the only reliable fallback for cron jobs.

## Verification Commands

```bash
# Quick test if a model will timeout
timeout 30 curl -X POST http://localhost:11434/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "glm4:9b", "messages": [{"role": "user", "content": "hi"}], "stream": false, "max_tokens": 10}'

# Check if model is GPU-accelerated
ollama ps
# Look for "GPU" in the output or check `nvidia-smi` / `rocm-smi` during inference

# CPU-only indicator: 100% CPU usage, 0% GPU, multi-minute response times
```

## Related

- `hermes-profile-management/references/openrouter-free-model-fallback.md` — working cloud fallback chain
- `infrastructure-triage/references/hardware-deployment-patterns.md` — GPU node deployment plans
- `devops/free-coding-agent` — Ollama-based coding agent patterns (uses small models intentionally)