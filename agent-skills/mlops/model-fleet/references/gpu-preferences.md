# GPU Preferences for SuccessBrian Ecosystem

## General Preference
- Minimum VRAM: **12 GB** (current), with a planned increase to **16 GB** minimum in the near future.
- Prefer AMD GPUs for lower power draw and open‑source driver stack (ROCm/HIP). NVIDIA GPUs are acceptable when their performance/power ratio is justified.

## Recommended GPUs (as of Aug 2026)

| GPU | VRAM | Typical TDP | Notes |
|-----|------|-------------|-------|
| **AMD Radeon RX 7900 XTX** | 24 GB GDDR6 | ~300 W | High bandwidth, strong FP16/BF16, excellent for vision‑heavy workloads (Qwen2‑VL‑72b, InternVL2‑26b). |
| **AMD Radeon RX 7900 XT** | 20 GB GDDR6 | ~260 W | Good balance of VRAM and power; suitable for medium‑sized LLMs and vision tasks. |
| **AMD Radeon RX 6900 XT** | 16 GB GDDR6 | ~300 W | Meets the upcoming 16 GB minimum VRAM target; solid FP16 performance. |
| **NVIDIA GeForce RTX 4090** | 24 GB GDDR6X | ~450 W | Highest FP16/BF16 throughput; power‑hungry, best paired with a low‑draw companion or used singly when power budget allows. |
| **NVIDIA GeForce RTX 3090 Ti** | 24 GB GDDR6X | ~350 W | Strong alternative to the 4090 with slightly lower power. |
| **NVIDIA GeForce RTX 3080 Ti** | 12 GB GDDR6X | ~320 W | Barely meets the current 12 GB floor; limited headroom for future 16 GB target. |
| **Intel Arc Pro B60 24 GB** | 24 GB GDDR6 | ~200‑250 W | Low‑power option; requires Intel Level Zero/Ze backend (`OLLAMA_USE_LIBUV=1`). Good when power conservation is paramount. |
| **Intel Arc Pro B60 Dual‑GPU 48 GB** | 48 GB GDDR6 (2×24 GB) | ~300‑350 W | Single‑card solution delivering 48 GB VRAM; ideal for Max Vision or splitting large LLMs. |
| **Intel Arc Pro B70 32 GB** | 32 GB GDDR6 | ~250‑300 W | High‑VRAM option; when power‑capped to ~150 W provides ample VRAM for 70B LLMs and vision models while keeping total draw under 650 W. |

## Power‑Budget Guidance (DL380p G8, single 750 W PSU)
- Base system (CPUs at base clock, RAM, storage, fans) ≈ 290‑320 W.
- Remaining budget for GPUs ≈ 350‑400 W.
- Example fits:
  - One RX 7900 XTX (≈ 300 W) + one RTX 3080 Ti (≈ 320 W) = ~620 W GPU draw → total ~920 W → both 750 W redundant PSUs share load (~460 W each). Acceptable with redundancy.
  - Two RX 6900 XT (≈ 300 W each) = ~600 W GPU draw → total ~900 W → PSUs share load (~450 W each).
  - For single‑PSU operation, limit each GPU to ≤ 150 W via power‑capping (see sysfs or `nvidia-smi -pl`) and keep CPUs at base clock → total ≈ 560‑590 W.

## Usage Notes
- **Vision‑heavy models** (Qwen2‑VL‑72b, InternVL2‑26b) benefit from high memory bandwidth; AMD RX 7900 XTX is preferred.
- **Large‑parameter LLMs** (Prometheus 32K/128K, Shakespeare) benefit from raw FP16/BF16 throughput; NVIDIA RTX 3090 Ti/4090 excel here.
- **Lightweight models** (Penny, Morpheus, Code, Router, Speech) can run on CPU or any GPU; assign to the lowest‑power available device to conserve energy.
- When mixing vendors, set environment variables per container: `HIP_VISIBLE_DEVICES=0` for AMD, `CUDA_VISIBLE_DEVICES=0` for NVIDIA, or leave unset for CPU fallback.

## Selected Configuration for DL380p G8 (as of Aug 2026)
- **GPUs:** Dual Intel Arc Pro B70 32 GB (each 32 GB GDDR6)
- **Power caps:** Each GPU limited to ~150 W via sysfs (`/sys/class/drm/cardX/device/hwmon/hwmonX/power1_cap`) or equivalent.
- **Total VRAM:** 64 GB (2 × 32 GB)
- **Power draw:** Base system (CPU @ base clock, RAM, storage, fans) ≈ 300 W; GPUs ≈ 300 W; total ≈ 600 W → under 650 W single‑PSU limit with headroom.
- **VRAM allocation:** 70 B LLM (4‑bit) uses ~35 GB weights + ~7 GB KV/cache/overhead ≈ 42 GB, leaving ~22 GB buffer for deep KV caching and partial vision acceleration.
- **Usage:** Ideal for high‑volume automated LLM and vision workloads while keeping the server within the 650 W continuous power ceiling.

## References
- AnythingLLM workspace: model‑fleet table, hardware‑compatibility list, power‑budget view.
- GPU vendor specifications (AMD Radeon RX 7900 series, NVIDIA RTX 40/30 series).
- ROCm documentation for HIP support on AMD GPUs.
- Intel Level Zero documentation for Ze backend.