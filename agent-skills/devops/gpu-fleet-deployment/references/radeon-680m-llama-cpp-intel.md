# Radeon 680M + llama.cpp Intel (Aoostar MACO Specific)

## Key Findings from 2026-08-26 Research

### 1. Vulkan/RADV Regression Workaround (PRIORITY)
- **Issue:** https://github.com/ggml-org/llama.cpp/issues/27360
  - Opened: 2026-08-19 by dallowayk
  - Affects: Radeon 680M iGPU with large models (14B+) in llama.cpp
  - Root cause: PR #26081 changed default `--load-mode` from `mmap` to `auto` for iGPUs
  - Symptoms: `radv/amdgpu: Not enough memory for command submission`, `ggml_vulkan: device lost`
  - **Workaround:** Always use `--load-mode mmap` with llama-server
  - **Relevance to Aoostar MACO:** Zero overhead on current 7B Q6_K model, essential for 14B+

### 2. Related Issues (Awareness Only)
- **Issue #27306**: draft-mtp DeviceLost during prompt on AMD RADV
  - Relevant only if using speculative decoding (MTP)
  - Not applicable to current 7B penny workload
- **Issue #27145**: ROCm 7.14.0 update for Docker builds (in progress)
- **Issue #27192**: hipBLAS 7.x compat — enum-type mismatch

### 3. Hardware Validation Points (From Deployment Docs)
- **iGPU VRAM Allocation:** 16 GB of 24 GB LPDDR5X-6400 via UMA
- **Model Fit:** Qwen2.5-7B-Q6_K = ~6.5 GB weights + ~0.77 GB KV cache per worker
- **Concurrency:** 2 workers fit within 16 GB allocation (~0 GB headroom)
- **Thermal Target:** GPU temp < 80°C under load
- **Power Target:** TDP = Performance (65-70W) locked + PBO Curve Optimizer -15 all-core

### 4. Recommended Build/Run Parameters
```bash
# Build
cmake -B build -DGGML_HIPBLAS=ON -DAMDGPU_TARGETS=gfx1031
cmake --build build --config Release -j$(nproc)

# Run (for 7B Q6_K)
./llama-server \
  --model /path/to/Qwen2.5-7B-Instruct-Q6_K.gguf \
  --host 0.0.0.0 --port 11434 \
  --n-gpu-layers 35 \
  --n-ctx 8192 \
  --n-batch 512 \
  --load-mode mmap \   # Critical workaround for #27360
  --cont-batching \
  --parallel 2
```

### 5. Post-Deploy Validation Steps
1. Verify PBO applied: `cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq`
2. 30-min burn-in with production workload
3. Watch for MCE errors: `dmesg -T | grep -iE "mce|machine check|hardware error|threshold"`
4. Check service logs: `journalctl -f -u penny-8k-worker-1 | grep -iE "error|panic|segfault|killed"`