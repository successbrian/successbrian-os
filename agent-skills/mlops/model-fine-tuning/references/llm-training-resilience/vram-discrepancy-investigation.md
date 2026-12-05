# VRAM Discrepancy Investigation - AMD Radeon 780M

## Summary
K11-Alpha with AMD Ryzen 7 7840U reports conflicting VRAM values:
- Kernel `/sys/class/drm/card0/device/mem_info_vram_total`: **4GB**
- PyTorch `torch.cuda.get_device_properties(0).total_memory`: **80GB**

## Root Cause
The Radeon 780M uses shared memory (GTT - Graphics Translation Table). PyTorch counts GTT as available VRAM, but it's actually system RAM mapped for GPU access. When VRAM is exhausted (4GB limit hit), the driver cannot allocate more and training hangs.

## Evidence

### 1. VRAM Values
```
$ cat /sys/class/drm/card0/device/mem_info_vram_total
4294967296  # 4GB in bytes

$ python3.12 -c "import torch; print(f'{torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f}GB')"
80.0GB
```

### 2. Training Pattern Observed
- Step 587: Completed in 4:13 min at 2.31 it/s
- Step 587 loss: 1.978e-05 (good)
- After step 587: Training hung indefinitely
- VRAM stuck at 86%, GPU use at 0%

### 3. Process Behavior
- Process shows CPU usage (378%) but VRAM not releasing
- Context switches: 60k+ voluntary, 129k+ non-voluntary
- No forward progress in trainer_state.json

## Solution Options

1. **CPU-only training** (working): Keep models on CPU, avoid VRAM limits entirely
2. **Bravo deployment**: If Bravo has dedicated VRAM (not 780M), use it
3. **Mixed precision**: Use 4-bit quantization to reduce VRAM requirements

## Commands for VRAM Diagnosis
```bash
# Physical VRAM
cat /sys/class/drm/card0/device/mem_info_vram_total

# GPU activity
rocm-smi --showuse

# Process GPU usage
python3 -c "import torch; print(f'{torch.cuda.memory_allocated(0)/1024**3:.1f}GB')"
```