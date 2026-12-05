# CPU LoRA Training — RAM Requirements

Estimates for LoRA fine-tuning (r=16, alpha=32) with bfloat16 base model on CPU.

| Model | Params | Base (bf16) | + LoRA/optim/acts | Total | Fits on |
|-------|--------|-------------|-------------------|-------|---------|
| Qwen2.5-7B | 7B | ~14 GB | ~4-6 GB | **~20 GB** | Alpha, Bravo, Gamma |
| Gemma 4-12B | 12B | ~24 GB | ~4-6 GB | **~28 GB** | Alpha, Bravo, Gamma |
| Qwen2.5-14B | 14B | ~28 GB | ~4-6 GB | **~35 GB** | Bravo, Gamma |
| Qwen 3.6-27B | 27B | ~54 GB | ~6-8 GB | **~62 GB** | Bravo (GPU), Gamma |
| Qwen2.5-32B | 32B | ~64 GB | ~4-6 GB | **~70 GB** | Gamma only |

## 8-bit Quantization
Using 8-bit reduces base model ~2x with minimal quality loss:
- Qwen 3.6-27B 8-bit: ~27 GB base + ~8 GB overhead = **~35 GB** (comfy on Bravo 96GB)
- Qwen2.5-7B 8-bit: ~7 GB base + ~5 GB = **~12 GB** (runs on 16GB machines)

## GPU-Accelerated (780M iGPU)
Bravo's Radeon 780M uses unified memory (all 96GB system RAM via ROCm GTT):
- Qwen 3.6-27B bf16 on 780M: ~62 GB total, est **2-5 min/step** (vs 40-80 min CPU)
- 10-15x speedup over CPU-only for matrix ops
- ROCm can be crashy on 780M — provide --cpu fallback flag
- Device detection: model opens /dev/kfd and /dev/dri/renderD128 when GPU available

## Hardware Context
- **Alpha** (K11): 90 GB, 8 threads — ~600-900s/step for Gemma 4-12B
- **Bravo** (K11): 96 GB, 8 threads — not yet set up (arrived Jul 4)
- **Gamma**: 64c Epyc, 125 GB — inbound-isolated, push via A2A
- **EPYC**: 128 GB — arriving mid-Jul

## Parallel Training
- Alpha can run Gemma 4-12B (~28 GB) + Qwen2.5-7B (~20 GB) = ~48 GB parallel
- Gamma can run Qwen2.5-32B solo (~70 GB) or two 7B models
- Bravo (96 GB) can run similar to Alpha once set up

## 4-bit Quantization
Using 4-bit (load_in_4bit=True via unsloth or bitsandbytes) reduces base model ~4x:
- Qwen2.5-7B 4-bit: ~4 GB base + ~5 GB overhead = **~9 GB**
- Much faster loading, 2-3x slower training (dequant on every forward pass)
- Only recommended with GPU; on CPU, bfloat16 is preferred
