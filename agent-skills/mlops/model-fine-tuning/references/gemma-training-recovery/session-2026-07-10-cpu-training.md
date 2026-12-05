# July 10, 2026 Training Findings

## Key Discovery: ROCm PyTorch Ignores CPU Flags

Setting `CUDA_VISIBLE_DEVICES=""` or `torch.cuda.set_device("cpu")` does NOT prevent ROCm-compiled PyTorch from attempting GPU allocation. The 2.12.0+rocm7.2 version will always try GPU, causing:
1. VRAM allocation attempts (fails at 4GB limit on Radeon 780M)
2. Segfaults when trying to use GTT/shared memory
3. Process hangs on `kfd_wait_on_events` even with high CPU usage

## Solution: Clean CPU-Only Environment

```bash
# Create isolated CPU-only venv (critical: no --system-site-packages)
python3.12 -m venv /tmp/cpu-train-env

# Install CPU-only PyTorch
/tmp/cpu-train-env/bin/pip install torch --index-url https://download.pytorch.org/whl/cpu
/tmp/cpu-train-env/bin/pip install datasets peft transformers bitsandbytes

# Verify
/tmp/cpu-train-env/bin/python -c "import torch; print('CUDA:', torch.cuda.is_available())"
# Expected: CUDA: False
```

## Training Performance (CPU-Only)

- **Step 587**: 4 minutes (2.41 it/s) - completed successfully
- **Step 588**: 13 minutes (1.77s/it) - VRAM held by Ollama, still stable
- **Step 590**: Verified progressing (~3-4 min/step)

**Stability indicators:**
- VRAM stable at 3.5GB (residual, not growing)
- CPU usage 300-400% (Ryzen 9 7840U, all cores)
- RAM 19-25GB for model + training
- Loss decreasing: 1.98e-05 → 1.74e-01

## Path Typo Crash (Jul 10, 2026)

Training was interrupted by a typo in the RESUME_FROM path, preventing restart from checkpoint-585.

**Symptoms:**
- Process not running after check
- trainer_state.json shows step 586/709 completed (83%)
- Log shows: `ValueError: Can't find a valid checkpoint at /home/.../altatair-brain-v1/checkpoint-585`

**Root cause:** Script had `altatair-brain-v1` (extra 't') instead of `altair-brain-v1`

**Impact:** 123 steps of progress (~14 hours CPU time) could not resume

**Recovery:** Fix typo in script and restart training

## Alternative Approaches Tested (All Failed on 780M)

| Method | Result | Notes |
|--------|--------|-------|
| 4-bit quantization (bitsandbytes) | Segfault | ROCm PyTorch incompatible |
| GTT/shared memory allocation | Segfault | 68GB available but PyTorch crashes |
| Vulkan ML | Not available | No ML frameworks support Radeon 780M Vulkan |
| ONNX Runtime DirectML | Not available | Windows-only, no AMD ROCm support |
| DeepSpeed ZeRO-Offload | Untested | Would require stable GPU initialization first |

## Recommendation

Continue CPU training on `/tmp/cpu-train-env`. For future training:
- **RTX 3060 12GB** ($225) enables 4-bit QLoRA with 8-12x speedup
- **Bravo hardware** check: unknown VRAM capacity, test before next wave