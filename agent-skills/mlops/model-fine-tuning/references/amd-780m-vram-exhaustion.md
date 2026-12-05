# AMD Radeon 780M VRAM Exhaustion (Jul 9-10, 2026)

## Symptom
Training process loads model successfully and runs ~70-120 minutes before hanging. CPU usage remains high (360%+) but no forward progress in steps. VRAM shows 86% utilization then crashes.

## Root Cause
- Gemma 4 12B requires ~48GB VRAM in bf16
- AMD 780M iGPU has ~4GB actual VRAM (shared memory reported as 78GB GTT by PyTorch)
- GPU memory thrashing occurs when model exceeds available VRAM
- libamdhip64.so GPF in dmesg confirms VRAM exhaustion

## Detection Pattern
```bash
# Check training logs for time-to-stall
grep -E "step [0-9]+" /home/llm-training/logs/cpu_train_*.log | tail -5

# Check for GPU errors
dmesg | grep -i "amdhip\|gart\|vram" | tail -10

# If no GPU but training was attempted:
grep "amdhip64" /var/log/kern.log 2>/dev/null | tail -5
```

## Resolution
1. **Use pure CPU mode**: Set `CUDA_VISIBLE_DEVICES=""` before training to force CPU-only execution
2. **Wait for Bravo**: A 96GB RAM system will provide better CPU training performance without GPU thrashing
3. **Verify VRAM before training**: Run a quick VRAM check to confirm model can fit

## Checkpoint Discrepancy
When DB reports step 598 but checkpoint-585 is highest, the discrepancy is due to:
- Callbacks update DB in real-time during training
- Checkpoints save every 15 steps (save_steps=15)
- Crash before next checkpoint save means DB > filesystem

## Reference Architecture
See also:
- `references/vram-stall-detection.md` — For 86% VRAM hang patterns
- `references/cpu-training-progress-verification.md` — For cross-checking DB/filesystem state