# GPU SIGSEGV Recovery Pattern (ROCm/AMD Radeon 780M)

## Problem

Gemma 4 12B fine-tuning on ROCm crashes with SIGSEGV (exit code -11) during training. Model loads successfully (~5 min) but segfaults occur during or immediately after the first training step.

## Environment

- GPU: AMD Radeon 780M Graphics (4GB dedicated VRAM, 68GB GTT shared)
- ROCm: 7.2.53211
- PyTorch: 2.12.0+rocm7.2 (ROCm-compiled, always attempts GPU)
- Model: google/gemma-4-12b with LoRA (r=16, alpha=32)

## VRAM Hard Limit (Jul 10 2026 Discovery)

Radeon 780M has **4GB dedicated VRAM** - this is a hard hardware limit that cannot be expanded.
- PyTorch ROCm reports 80GB (GTT/shared) but segfaults on actual allocation
- Gemma 4 12B requires minimum 8GB VRAM even in 4-bit mode
- bitsandbytes 4-bit quantization STILL segfaults on ROCm (GPU allocation attempted)
- VRAM stable at ~3.5GB during CPU training = ROCm driver overhead, not model usage

## VRAM Requirements vs Reality

| Model | Precision | VRAM Required | Radeon 780M |
|-------|-----------|---------------|-----------|
| Gemma 4 12B | bf16 | ~24GB | ❌ No (4GB hard limit) |
| Gemma 4 12B | int8 | ~12GB | ❌ No |
| Gemma 4 12B | 4-bit | ~8GB | ❌ Segfault on ROCm |
| Qwen 2.5 7B | Q4_K_M | ~4.7GB | ✅ Fits in Ollama |

## Hardware Solutions

1. **RTX 3060 12GB** (~$225) - Best value GPU under $300
2. **RX 7600** (~$200) - AMD alternative with 16GB VRAM
3. **Cloud GPU** - NVIDIA A10/A100 with CUDA (full compatibility)

## Observed Symptoms

1. Model loads on GPU: `Model loaded in 384-401s`
2. Log shows step progression: `0/709` then `83% | 586/709`
3. Process dies without completing checkpoint save
4. No error in log file - process just exits

## Root Cause

Gemma 4 12B with bfloat16 quantization has known ROCm kernel compatibility issues. The transformers library calls ROCm kernels that segfault on certain tensor operations during backpropagation.

Evidence:
- `/dev/kfd` and `/dev/dri/renderD128` are opened (GPU access)
- Process shows `R` (running) state but exits within minutes
- trainer_state.json mtime doesn't update past step 585

## Workaround (Revised Jul 10 2026)

**CPU-only venv is the proven solution:**

```bash
# Create isolated CPU environment (critical on ROCm systems)
python3 -m venv /tmp/cpu-train-env
/tmp/cpu-train-env/bin/pip install torch --index-url https://download.pytorch.org/whl/cpu
/tmp/cpu-train-env/bin/python scripts/resilient_train_cpu_only.py
```

Force-CPU flags are unreliable with ROCm-compiled PyTorch (2.12.0+rocm7.2) - it will still attempt GPU allocation and hang.

## Performance Comparison

| Mode | Model Load | Training Time | Stability |
|------|------------|---------------|-----------|
| GPU (ROCm) | ~5 min | ~2 hours | Unreliable (SIGSEGV) |
| CPU | ~1-2 min | ~10 hours | Reliable |

## Alternative Remedies (Untested)

1. Disable bfloat16: `bf16=False` in TrainingArguments
2. Use fp16 instead: `fp16=True` (may work on ROCm)
3. Different model: Qwen 3.6 27B or Qwen 2.5 7B have better ROCm support
4. Cloud GPU: NVIDIA A10/A100 with CUDA (full compatibility)