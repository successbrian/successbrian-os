# ROCm VRAM Monitoring for Training Verification

## VRAM Spike as GPU Usage Proof

When ROCm detects GPU but processes crash, VRAM monitoring provides the smoking gun:

```bash
# Monitor VRAM during training
rocm-smi --showmeminfo vram | grep Used

# Expected VRAM values:
# - Baseline (cached): ~3.5 GB
# - Model loading on GPU: 24-30 GB spike (Gemma 4 12B in bf16)
# - Training active: 24-30 GB sustained (model resides on device)
# - After crash: drops back to ~3.5 GB (cached) or 0
```

## Process-to-GPU Verification

```bash
# Check if process is actually using GPU
ls -la /proc/<pid>/fd/ | grep -E "kfd|renderD128"

# If FDs show /dev/kfd and /dev/dri/renderD128, process has GPU access
# Even if --cpu flag is passed, ROCm may still intercept
```

## Pattern Observed (Jul 9, 2026)

- VRAM spiked to **30 GB** during model loading (proof GPU was used)
- Process crashed within minutes of loading complete
- VRAM returned to ~3.5 GB (cached state)
- **Conclusion**: 780M ROCm loads model but crashes during training compute

## Differentiating Cached vs Active VRAM

| Indicator | Cached VRAM | Active GPU Usage |
|-----------|-------------|------------------|
| `rocm-smi --showpids` | "No KFD PIDs" | Lists PIDs |
| VRAM value | 3.4-3.7 GB | 24-30+ GB |
| Process FDs | None with kfd/render | Has /dev/kfd symlink |
| CPU usage | Low (0-5%) | Low during GPU ops (GPU does work) |