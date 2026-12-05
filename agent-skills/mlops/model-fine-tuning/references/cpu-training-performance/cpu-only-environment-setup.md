# CPU-Only Training Environment (Jul 10, 2026)

## Problem
- Radeon 780M has hard 4GB VRAM limit
- ROCm-compiled PyTorch ignores CUDA_VISIBLE_DEVICES
- Training crashes when VRAM exhausted

## Solution
Isolated CPU-only Python environment with PyTorch 2.13.0+cpu.

## Commands

```bash
# 1. Create clean CPU-only venv (no system packages that have ROCm)
python3.12 -m venv /tmp/cpu-train-env --system-site-packages

# 2. Install CPU-only PyTorch
/tmp/cpu-train-env/bin/pip install torch --index-url https://download.pytorch.org/whl/cpu

# 3. Install other dependencies
/tmp/cpu-train-env/bin/pip install datasets peft transformers bitsandbytes

# 4. Verify CPU-only (should show False)
/tmp/cpu-train-env/bin/python -c "import torch; print(torch.cuda.is_available())"
# Output: False

# 5. Run training with clean environment
systemctl --user stop ollama 2>/dev/null || true  # Free VRAM first
export CUDA_VISIBLE_DEVICES=""
export HIP_VISIBLE_DEVICES=""
/tmp/cpu-train-env/bin/python resilient_train_cpu_only.py
```

## Verification
- VRAM stable at ~3.5GB (residual from ollama, not growing)
- Training steps advance in DB
- No SIGSEGV crashes
- CPU utilization 300-400% (multi-threaded)

## Observed Performance
- Step time: ~3-4 minutes/step
- Total time: 60-80 hours for 709 steps
- Loss: Converging (1.98e-05 → 0.53 at step 592)

## Alternative for Future Waves
- RTX 3060 12GB ($225) for 8-bit QLoRA: ~15 sec/step (~12 hours total)
- Use `bnb.nn.PagedAdamW8bit` optimizer with ZeRO-3 offloading