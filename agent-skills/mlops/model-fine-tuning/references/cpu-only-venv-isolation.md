# CPU-Only PyTorch Environment (AMD ROCm Systems - Jul 10 2026)

When PyTorch is ROCm-compiled, `use_cpu=True` and `CUDA_VISIBLE_DEVICES=""` are unreliable - the libraries still attempt GPU allocation.

## Detection

```bash
# Check if torch is ROCm-compiled
python3 -c "import torch; print(torch.__version__)"
# If output contains +rocm, GPU will be attempted regardless of flags
```

## Solution: Isolated CPU venv

```bash
# Create clean CPU-only environment (no system packages)
python3 -m venv /tmp/cpu-train-env

# Install CPU-only PyTorch
/tmp/cpu-train-env/bin/pip install torch --index-url https://download.pytorch.org/whl/cpu

# Install training dependencies
/tmp/cpu-train-env/bin/pip install transformers peft bitsandbytes datasets

# Run training
/tmp/cpu-train-env/bin/python /path/to/training_script.py
```

## Verification

```bash
/tmp/cpu-train-env/bin/python -c "import torch; print('CUDA:', torch.cuda.is_available())"
# Should print: CUDA: False
```

## VRAM Monitoring During CPU Training

When running CPU training on an ROCm system, VRAM may show ~3.5GB used (ROCm driver overhead). This is OK as long as:

1. VRAM is **stable** (not growing)
2. Process CPU usage is high (actually computing)
3. training_state.json updates with each step

If VRAM grows during training, the system has switched to GPU and may hang.