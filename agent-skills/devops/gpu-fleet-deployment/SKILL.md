---
name: gpu-fleet-deployment
description: Deploy GPU fleet — DL380, K11, Aoostar, budget procurement.
category: devops
tags: [gpu, fleet, deployment, dl380, k11, aoostar, inference, budget]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# GPU Fleet Deployment — All Nodes

**Trigger:** Use when deploying GPU compute across the fleet: DL380 internal GPUs, K11 OCuLink eGPU, Aoostar OCuLink eGPU. Covers BIOS, power capping, burn-in, and budget procurement. See also `hardware-deployment-patterns` for bare-metal iGPU inference appliance builds (Aoostar MACO strip-down).

**Authority:** Altair (VP Infrastructure) — GPU deployment across all inference nodes.

---

## Fleet Overview

| Node | Platform | GPU Deployment | VRAM | Budget |
|------|----------|----------------|------|--------|
| DL380-Gen8-1 | HPE DL380 Gen8 | 2× RTX 3090 24GB internal | 48GB | $1,200-1,400 |
| DL380-Gen8-2 | HPE DL380 Gen8 | 2× RTX 3090 24GB internal | 48GB | $1,200-1,400 |
| K11-Alpha | GMKtec K11 | 1× RTX 3090 24GB eGPU | 24GB | $600-700 |
| K11-Bravo | GMKtec K11 | 1× RTX 3090 24GB eGPU | 24GB | $600-700 |
| Aoostar24-680M-A | Aoostar MACO | Integrated Radeon 680M (bare-metal appliance) | 16 GB UMA | $225 (already acquired) |
| Aoostar24-680M-B | Aoostar MACO | Integrated Radeon 680M (bare-metal appliance) | 16 GB UMA | $225 (already acquired) |

**Note:** Aoostar MACO nodes use integrated Radeon iGPU (680M/780M) sharing system RAM via UMA — NOT discrete RTX cards. These are deployed as bare-metal inference appliances (see `hardware-deployment-patterns` → "Bare-Metal Inference Appliance" pattern). The RTX 3090 eGPU plan for Aoostar (previously "Aoostar24-680M-A/B") has been superseded by the integrated iGPU approach.

#### AMD Radeon 680M iGPU Specific Considerations
For Aoostar MACO nodes (Ryzen 7 6850H + Radeon 680M iGPu):

##### Vulkan/RADV Regression Workaround
- **Issue:** llama.cpp versions after commit b10470 (PR #26081) experience Vulkan device loss on Radeon 680M with large models (llama.cpp #27360)
- **Symptoms:** `radv/amdgpu: Not enough memory for command submission`, `ggml_vulkan: device lost`
- **Workaround:** Always use `--load-mode mmap` with llama-server (zero overhead on current 7B models, essential for 14B+)
- **Reference:** https://github.com/ggml-org/llama.cpp/issues/27360

##### Recommended Thermal/Power Settings
- **BIOS:** UMA Frame Buffer = 16 GB, TDP = Performance (65-70 W) locked
- **PBO Curve Optimizer:** -15 all-core (undervolt for cooler turbo clocks)
- **OS Governor:** `ondemand` (scales down at idle, boosts to 4.7 GHz on demand)
- **Validation:** Run 30-min burn-in with production workload, check for MCE errors
- **Reference:** See deployment docs for Aoostar24-680M-A/B (updated with PBO Curve Optimizer -15, ondemand governor, and --load-mode mmap)

##### VRAM/UMA Allocation
- 16 GB of the 24 GB LPDDR5X-6400 RAM is allocated to iGPU via UMA
- Validated for Qwen2.5-7B-Q6_K: ~6.5 GB model weights + ~0.77 GB KV cache per worker
- Two concurrent workers fit within 16 GB allocation with ~0 GB headroom
- **Note for penny model runners:** Keep GPU workloads within 16GB UMA for 24/7 stability; use GTT overflow only on planner nodes for larger models/contexts.

**Scaling Decision Framework (Cost-per-Token Economics):**  
- **Penny Model Workers** (Aoostar MACO): Deploy many low-cost nodes (16GB UMA) for high-volume, simple tasks (email parsing, lead extraction). Maximize throughput/dollar at ~$225/node.  
- **Planner Nodes** (8700G+ with 32-64GB RAM): Use for complex reasoning, work-breakdown, and large-model inference (>16GB VRAM). These are force multipliers that let penny workers handle atomic subtasks.  
- **Do NOT multi-instance workers on single nodes**: Memory bandwidth is shared. 4 concurrent llama-server instances halve token speed for each. Instead, deploy 4 nodes × 1 worker = 4× throughput at same cost/tokens.  
- **Rule of thumb**: If a single Aoostar node can handle your daily volume with <75% utilization, add 2-3 more nodes for redundancy. Only consider 32GB+ systems if you need to run models requiring >16GB VRAM or >25GB GTT allocation.
- **Training/Fine-tuning:** Per Gemini Pro research and team consensus, all model training and fine-tuning occurs on external machines (VPS, GPU instances, etc.). Aoostar nodes remain pure inference engines (penny-8k workers only).

##### Graphics Translation Table (GTT) for Exceeding UMA Limits
- **Concept:** Linux `amdgpu` driver can dynamically assign system RAM to iGPU beyond BIOS UMA limit using GTT
- **Why it works:** iGPU shares physical RAM with CPU; UMA (BIOS) and GTT (OS) access same memory channels
- **Configuration:** Modify GRUB to increase TTM page limit
  ```bash
  sudo nano /etc/default/grub
  # Edit line: GRUB_CMDLINE_LINUX_DEFAULT="quiet splash amdttm.pages_limit=XXXX ttm.pages_limit=XXXX"
  ```
  - Page calculation: `(Target GPU RAM in bytes) / 4096`
  - Example for 96GB GPU on 192GB system: `(96 * 1024^3) / 4096 = 25,165,824 pages`
  - Example for 24GB GTT on 32GB system: `(24 * 1024^3) / 4096 = 6,291,456 pages`
- **Apply:** `sudo update-grub && sudo reboot`
- **Verify:** `watch -n 1 "cat /sys/kernel/debug/dri/0/amdgpu_vram_vis_total"`
- **Operational Reality:** Monitor total system footprint closely; avoid OOM kills by keeping combined UMA+GTT allocation ≤ 80% of total RAM for 24/7 stability
- **Reference:** Gemini Pro Round 19 research on penny model training optimization

#### Phased Deployment Strategy
- Deploy Aoostar24-680m-a (Node A) first as baseline penny-8k worker
- Validate stability, performance, and thermal limits with production workload
- Once Node A is stable, clone to Aoostar24-680m-b (Node B) as test node
- Use Node B to trial optimizations (e.g., PBO offset, CPU governor, prompt caching) before promoting to both nodes

**Total GPU Budget (DL380 + K11 only):** ~$4,900-5,400 for 4 nodes (vs $15,000+ for new equivalents)

---

## Deployment References

| Platform | Reference Doc |
|----------|---------------|
| DL380 Gen8 (internal PCIe) | `references/dl380-rtx3090-deployment.md` |
| K11 OCuLink eGPU | `references/k11-oculink-egpu-deployment.md` |
| Aoostar bare-metal appliance | `references/aoostar24-680m-a-strip.md` (in `hardware-deployment-patterns`) |
| Budget GPU Procurement | `references/budget-gpu-procurement.md` |
| AMD GTT Configuration | `templates/grub_gtt_config.template` |

---

## Consolidated Procurement List

| Item | Qty | Est. Cost | Priority |
|------|-----|-----------|----------|
| RTX 3090 24GB (used) | 4 | $2,400-2,800 | HIGH |
| OCuLink cables (SFF-8612, 0.5m) | 2 | $50-80 | HIGH |
| eGPU adapters (ADT-Link R43SG) | 2 | $100-150 | HIGH |
| 12V 300W PSUs for adapters | 2 | $80-120 | HIGH |

**Grand Total: ~$2,630-3,470** for DL380 + K11 GPU fleet (Aoostar nodes use integrated iGPU — no eGPU needed)

---

## Unified Burn-In Protocol

All GPU nodes must pass 2-hour burn-in:

| Metric | DL380 (2×3090) | K11 (1×3090) | Aoostar (680M integrated) |
|--------|----------------|--------------|--------------------------|
| GPU power | ≤ 205W/card | ≤ 205W | N/A (iGPU) |
| GPU temp | < 78°C | < 78°C | < 80°C (iGPU thermal) |
| PSU headroom | > 10% | > 10% | N/A |
| XID errors | 0 | 0 | N/A (no discrete GPU) |
| Throttling | None | None | None |

---

## Monitoring Integration

All GPU nodes expose Prometheus metrics via node_exporter + GPU collector:

```yaml
# Prometheus scrape config
- job_name: 'gpu-fleet'
  static_configs:
  - targets: ['dl380-node-1:9835', 'dl380-node-2:9835', 'k11-alpha:9835', 'k11-bravo:9835']
```

**Aoostar nodes** use node_exporter with ROCm metrics (`rocm-smi` collector) instead of `nvidia-smi` — they expose GPU utilization, temperature, and power via ROCm, not NVIDIA's exporter.

### Alert Rules (Unified)
```yaml
groups:
- name: gpu-fleet
  rules:
  - alert: GPUOverTemp
    expr: gpu_temperature_celsius > 78
    for: 5m
    labels: { severity: critical }
  - alert: GPUPowerThrottle
    expr: gpu_power_watts > (gpu_power_limit_watts * 1.02)
    for: 2m
    labels: { severity: warning }
  - alert: GPUXIDError
    expr: increase(gpu_xid_errors_total[5m]) > 0
    labels: { severity: critical }
  - alert: PSUHeadroomLow
    expr: (psu_power_watts / psu_max_watts) > 0.9
    for: 5m
    labels: { severity: warning }
```

---

## Rollback Plan (Unified)

If any node fails validation:
1. Remove GPUs → revert BIOS to defaults
2. Document failure in `public.node_services` status = `failed`
3. Fallback: CPU-only inference on remaining nodes
4. Re-procure when budget allows

---

## Sign-Off (Per Node Type)

**Discrete GPU nodes (DL380, K11):**
- [ ] Physical install complete
- [ ] BIOS configured (power limits, fans max)
- [ ] Power cap service active
- [ ] 2-hour burn-in passed all thresholds
- [ ] Ollama/vLLM serving models
- [ ] Prometheus alerts configured
- [ ] `public.node_services` updated to `running`

**Integrated iGPU nodes (Aoostar MACO):**
- [ ] Strip-down script executed (Ubuntu minimal → inference appliance)
- [ ] BIOS: UMA carve-out set, performance governor, unused I/O disabled
- [ ] llama.cpp built with HIP (gfx1031 for 680M)
- [ ] Q6_K model downloaded, systemd services installed with MemoryMax/CPUQuota
- [ ] Tailscale, node_exporter + ROCm metrics configured
- [ ] Smoke test: 2× penny-8k workers at >13 tok/s sustained

**Deployment complete when all checkboxes ticked for all active nodes.**