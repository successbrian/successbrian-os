# VRAM Stall Detection Pattern

## Hard VRAM Limit (Jul 10 2026 Update)

**Radeon 780M has EXACTLY 4GB dedicated VRAM** - this is a hard limit that cannot be expanded.

### Detection - Check Actual VRAM

```bash
cat /sys/class/drm/card0/device/mem_info_vram_total
# Returns: 4294967296 (exactly 4GB)
```

### VRAM Usage Patterns

- **3.4-3.7GB stable** = Model failed to fully load on GPU, ROCm libraries still active
- **Growing during training** = Actual GPU compute (rare on Gemma 4)
- **kfd_wait_on_events** in process stack = Waiting for AMD GPU with active context

### Solution

Use CPU-only PyTorch environment - ROCm-compiled PyTorch ALWAYS attempts GPU.

**Critical finding**: When VRAM reaches **86%** on Radeon 780M, training hangs at 0% progress.

### Detection Pattern

```bash
# VRAM monitoring before starting training
rocm-smi 2>/dev/null | grep -E "[0-9]+%"; echo "---"
# If VRAM is already high, training WILL stall

# Training log will show stuck progress:
#   0%|          | 0/709 [00:00<?, ?it/s]
# But process CPU time keeps growing with no forward progress

# Process shows high context switches but no step advancement:
cat /proc/<pid>/status | grep -E "^voluntary|^nonvoluntary"
# High numbers but state file (training_state.json) doesn't update
```

### Root Cause Analysis

- VRAM reaches 86% → training hangs
- Model: Gemma 4 12B with LoRA (656 trainable params)
- Radeon 780M iGPU VRAM: ~8-16 GB total
- Expected VRAM for model: ~8-10 GB
- VRAM fragmentation prevents optimizer gradient allocation

### Mitigation

1. **Stop training immediately** when VRAM shows 86% stuck
2. **Use Bravo hardware** (different node with better VRAM management)
3. **CPU fallback**: Add `CUDA_VISIBLE_DEVICES=""` but this still detects ROCm
4. **True CPU-only**: Set env var BEFORE importing torch, or use `--cpu` if supported

## Checkpoint Discrepancy Pattern

When DB reports step 598/709 but `checkpoint-585` is the highest directory, the gap indicates:
- Callbacks update DB in real-time during training (every step)
- Checkpoints save every 15 steps (`save_steps=15`)
- Process crashed before next checkpoint save
- DB state is "memory" state; filesystem state is "disk" state

**Detection:**
```bash
# Compare DB vs filesystem state
ps aux | grep train_altair_brain | grep -v grep  # Should be empty if crashed

# Check all potential checkpoint locations
ls -d ~/.hermes/profiles/altair/models/*/checkpoint-* 2>/dev/null | sort -V
ls -d /home/llm-training/models/*/checkpoint-* 2>/dev/null | sort -V

# Check log file mtimes for hung processes
ls -lat /home/llm-training/logs/train_*.log 2>/dev/null | head -5
```

**Interpretation:**
- No running process + DB > filesystem step = crashed before save
- Use highest checkpoint for resume point

## Cross-Reference

See `rocm-sigsegv-recovery.md` for the full solution (CPU-only venv).
See `auto-detect-gpu-cpu-mode.md` for CPU fallback techniques.