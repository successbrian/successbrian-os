# Auto-Detect GPU/CPU Mode Technique

## Problem
Training script was hardcoded for CPU-only mode (`use_cpu=True`), requiring manual editing to run on different hardware.

## Solution (Jul 9, 2026)
Auto-detect based on `CUDA_VISIBLE_DEVICES` environment variable:
```python
# In TrainingArguments:
use_cpu=os.environ.get("CUDA_VISIBLE_DEVICES", "") == "",
```

## How It Works
- **Alpha (CPU)**: `CUDA_VISIBLE_DEVICES=""` → use_cpu=True
- **Bravo (iGPU)**: No env var or unset → use_cpu=False, uses GPU

## Usage
```bash
# Run on Alpha (CPU-only)
CUDA_VISIBLE_DEVICES="" python3.12 scripts/resilient_train.py

# Run on Bravo (iGPU)
python3.12 scripts/resilient_train.py
```

This pattern allows the same training script to work across different hardware configurations without modification.