# Aoostar24-680m 4-Node MACO Cluster Plan
**Date:** 2026-09-03  
**Owner:** altair  

## Objective
Deploy a 4-node cluster of Aoostar24-680m-a/b machines as pure inference engines (penny-8k workers) for MSV listing parsing, lead email extraction, scam classification, and other LLM-based tasks.

## Hardware Specification (per node)
- **CPU:** AMD Ryzen 7 6850H (8C/16T, Zen 3+, up to 4.7 GHz boost)
- **iGPU:** Radeon 680M (12 CUs, RDNA 2, 2.4 GHz) with 16 GB UMA VRAM (from 24 GB LPDDR5X‑6400)
- **RAM:** 24 GB LPDDR5X‑6400 (soldered)
- **Storage:** 1× M.2 2280 NVMe (1 TB OS + models)
- **Network:** 2× 2.5 GbE (Intel I226‑V) + 2× USB4 40 Gbps
- **Power:** 120 W DC brick
- **BIOS Settings:** UMA=16 GB, TDP=Performance (65‑70 W) locked, PBO Curve Optimizer = –15 all‑core, CPU governor = ondemand

## Software Stack
- **OS:** Ubuntu 24.04 LTS Server (Minimal Install)
- **llama.cpp:** HIP backend, target gfx1031 (Radeon 680M)
- **Model:** Qwen2.5-7B-Instruct-Q6_K.gguf (~6.5 GB)
- **Inference:** llama-server with --n-gpu-layers 999 --ctx 8192 --batch 512 --parallel 2 --cont-batching --cache-type-k q4_0 --cache-type-v q4_0 --temp 0.1 --host 0.0.0.0 --load-mode mmap
- **Services:** Two systemd instances per node (worker‑1 & worker‑2) on ports:
  - Node a: 11434/11435
  - Node b: 11436/11437  
  - Node c: 11438/11439
  - Node d: 11440/11441

## Cluster Architecture
- All 8 workers (2 per node × 4 nodes) pull tasks from shared `ecosystem_central.penny_task_queue`
- Natural load balancing via `FOR UPDATE SKIP LOCKED` when claiming tasks
- Target throughput: ~480 tasks/hr cluster‑wide (60 tasks/hr per worker)

## Validation Criteria
- Per‑node: Smoke test pass, ≥60 tasks/hr/worker load test, clean 30‑min burn‑in, VRAM <15.5 GB, GPU temp <85 °C
- Cluster: Observe balanced work distribution, monitor for error increases, 24‑hr soak test

## Notes
- See full plan at `/home/successbrian/workspace/AOOSTAR_4CLUSTER_PLAN.md`
- This complements existing Aoostar references (aoostar24-680m-a-deployment.md, aoostar-maco-bringup-pattern.md)