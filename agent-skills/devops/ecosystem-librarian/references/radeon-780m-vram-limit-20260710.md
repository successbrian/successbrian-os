# AMD Radeon 780M VRAM Limit - July 10, 2026

## Hardware Constraint
GMKtec K11 (Alpha) AMD Radeon 780M iGPU has **hard 4GB dedicated VRAM limit**. This is **not expandable**.

## VRAM Requirements vs Reality

| Model | Precision | VRAM Required | Radeon 780M |
|-------|-----------|---------------|-----------|
| Gemma 4 12B | bf16 | ~24GB | ❌ No |
| Gemma 4 12B | int8 | ~12GB | ❌ No |
| Gemma 4 12B | 4-bit (QLoRA) | ~8GB | ❌ Segfault on ROCm |
| Gemma 4 12B | CPU (no GPU) | ~9GB RAM | ✅ Works |

## Why ROCm Solutions Failed

1. **4-bit quantization** - bitsandbytes installed but still crashes
2. **Vulkan/DirectML** - No ML support in ONNX Runtime for this AMD setup
3. **GTT/shared memory** - 68GB available but PyTorch ROCm segfaults on allocation
4. **CUDA_VISIBLE_DEVICES/HIP_VISIBLE_DEVICES** - ROCm-compiled PyTorch ignores these

## Working Solution: Clean CPU-only Environment

Created `/tmp/cpu-train-env` with PyTorch 2.13.0+cpu (index-url https://download.pytorch.org/whl/cpu)

**Script:** `/home/llm-training/scripts/resilient_train_cpu_only.py`

**Performance:** ~3-4 minutes per step, 60-80 hours for full 122-step run

## VRAM Leak Confusion

The VRAM shows ~3.5GB usage but this is **residual from other processes** (Ollama/Qwen):
- `lsof | grep driver.cpython` shows no training process using ROCm
- VRAM is **stable** (not growing) during training
- This confirms CPU-only execution

## Alternative Paths Tried

1. **DeepSpeed ZeRO-Offload** - Would work but PCIe overhead makes it slower than pure CPU on this hardware
2. **FSDP with CPU offload** - Too complex for the marginal speedup
3. **NVMe offloading** - Extreme slowness, not worth it

## For Next Training Wave

Acquire dedicated GPU:
- **RTX 3060 12GB** - $225, enables 4-bit QLoRA training at ~20x speedup
- This was identified as the sweet spot in infrastructure-planning skill