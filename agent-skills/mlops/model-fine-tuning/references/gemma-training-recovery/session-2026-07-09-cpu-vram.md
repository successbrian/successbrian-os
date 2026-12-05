# Radeon 780M iGPU VRAM Investigation (Jul 9, 2026)

## Hard VRAM Limit (Confirmed)

The Radeon 780M iGPU in GMKtec K11 Alpha has exactly **4GB dedicated VRAM**. This is HARD LIMIT that cannot be expanded via GTT/shared memory.

```bash
# VRAM total check
cat /sys/class/drm/card0/device/mem_info_vram_total
# Output: 4294967296 bytes = 4GB exactly

# VRAM used check  
cat /sys/class/drm/card0/device/mem_info_vram_used
# Output: 3690414080 bytes (~3.7GB) - this is residual allocation
```

## Why GTT Doesn't Work for Training

While `mem_info_vram_used` shows ~3.7GB used, this can include:
1. Ollama/Qwen model loading (~3.5GB for 7B model)
2. ROCm driver base allocation
3. Stale allocations from crashed processes

**Critical finding**: PyTorch ROCm **segfaults** when trying to allocate into GTT/shared memory, even though 68GB is available. The ROCm memory allocator in PyTorch 2.12.0+rocm7.2 is incompatible with GTT allocation for training.

## Detection Pattern

When training stalls on 780M:
```bash
# Check VRAM growth
for i in 1 2 3 4 5; do 
    sleep 60
    echo "VRAM: $(cat /sys/class/drm/card0/device/mem_info_vram_used) bytes"
done
# If VRAM grows, you're hitting the limit

# Check process stack for KFD waits
cat /proc/$PID/task/*/wchan | grep kfd_wait_on_events
# If found, process is stuck waiting for GPU that can't satisfy request
```

## 780M Training Recommendations

1. **Qwen 2.5 7B**: Maximum viable model for iGPU training (~7GB VRAM needed)
2. **Gemma 4 12B**: **Impossible** on 780M - requires 24GB even with LoRA
3. **Workaround**: Use CPU-only PyTorch in isolated venv
   - Create clean venv without system packages
   - Install CPU-only PyTorch from pytorch.org
   - Verify `torch.cuda.is_available() == False`