# Radeon 780M VRAM Specifications (Jul 9, 2026)

## Hardware Specs
- **GPU**: AMD Radeon 780M Graphics (Phoenix3 / Ryzen 7 7840U)
- **Dedicated VRAM**: 4GB (4294967296 bytes)
- **Shared System Memory (GTT)**: 68GB

## Verification Commands
```bash
# Check VRAM (dedicated - CANNOT be changed)
cat /sys/class/drm/card0/device/mem_info_vram_total

# Check VRAM used
cat /sys/class/drm/card0/device/mem_info_vram_used

# Check shared memory (GTT)
cat /sys/class/drm/card0/device/mem_info_gtt_total
```

## Training Requirements
| Model | VRAM Needed | Feasible on 780M |
|-------|-------------|------------------|
| Gemma 4 12B (bfloat16) | 24GB | ❌ No (max 4GB dedicated) |
| Gemma 4 12B (int8) | 12GB | ❌ No |
| Gemma 4 12B (4-bit) | 8GB | ❌ No |
| Qwen 2.5 7B (Q4_K_M) | 4.7GB | ✅ Yes (fits in shared GTT) |
| Qwen 2.5 7B (int8) | 7GB | ✅ Yes |

## Key Insight
PyTorch ROCm reports "80GB available" but this is **shared system memory** (GTT), not dedicated VRAM. Training large models (12B+) will stall when VRAM exhausts despite GTT showing available space.

## Solutions
1. **CPU-only training** - Works but ~60-80 hours for Gemma 4
2. **Acquire discrete GPU** - RTX 3060 12GB ($225) or better
3. **Use Qwen 2.5** - Fits in VRAM for inference
4. **Bravo machine** - If it has dedicated GPU, migrate training there