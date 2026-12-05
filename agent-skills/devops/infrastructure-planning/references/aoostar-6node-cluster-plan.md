# Aoostar24-680m 6-Node MACO Cluster Plan
**Date:** 2026-09-03  
**Owner:** altair  
**Evolution from:** 4-node plan (aoostar-4node-cluster-plan.md)  

---

## Objective
Deploy a 6-node cluster of Aoostar24-680m-a/b machines with **dual-mode operation**:
- **Default mode:** 12-worker data-parallel 7B cluster (penny-8k workers) for high-volume grunt work
- **Heavy mode:** 96 GB VRAM pool for 70–72B Q4–Q6 models via model-parallel inference (distllama / llama.cpp RPC)

---

## Hardware Specification (per node)
| Component | Spec |
|-----------|------|
| **CPU** | AMD Ryzen 7 6850H (8C/16T, Zen 3+, up to 4.7 GHz boost) |
| **iGPU** | Radeon 680M (12 CUs, RDNA 2, 2.4 GHz) |
| **UMA VRAM** | 16 GB (from 24 GB LPDDR5X-6400 soldered) |
| **RAM** | 24 GB LPDDR5X-6400 (soldered, non-upgradeable) |
| **Storage** | 1× M.2 2280 NVMe (1 TB OS + models) |
| **Network** | 2× 2.5 GbE (Intel I226-V) + 2× USB4 40 Gbps |
| **OCuLink** | 1× SFF-8612 PCIe 4.0×4 (reserved for future eGPU) |
| **Power** | 120 W DC brick |
| **BIOS** | UMA=16 GB, TDP=Performance (65-70 W) locked, PBO Curve Optimizer = -15 all-core, CPU governor = ondemand |

---

## Cluster Totals (6 nodes)
| Resource | Total |
|----------|-------|
| **Aggregate VRAM** | **96 GB** (6 × 16 GB) |
| **Aggregate system RAM** | 144 GB (6 × 24 GB) |
| **7B data-parallel workers** | 12 (2 per node) |
| **Max model size (model-parallel)** | 70-72B Q4_K_M (~40 GB) to Q6_K (~60 GB) |
| **Power (full load)** | ~720 W + switch |
| **Switch ports needed** | 7 (6 nodes + 1 uplink) → **8-port 10 GbE switch required** |

---

## Network Topology
### Primary: 10 GbE (model-parallel traffic)
- **Switch:** Netgear XS708E (8-port 10 GbE unmanaged) or TP-Link TL-SX1008
- **Connection:** USB-C → 10 GbE adapters (AQC111C/AQC112C chipset, e.g., Plugable USBC-10G-LAN) on **USB-C #1** of each node
- **Cabling:** Cat6a patch cables
- **Why 10 GbE:** Model-parallel 70B Q6_K passes ~2× activations of Q4; 2.5 GbE becomes bottleneck (~30% latency penalty)

### Secondary: 2.5 GbE (management / fallback)
- Built-in I226-V ports on each node
- Can connect to existing LAN for internet, Tailscale, package updates
- **OCuLink remains completely free** for future eGPU/NVMe-oF

---

## Software Stack

### Default Mode: 7B Data-Parallel (penny-8k)
- **Model:** Qwen2.5-7B-Instruct-Q6_K.gguf (~6.5 GB)
- **Per node:** 2× llama-server workers
- **Ports:** 11434/11435 (node a), 11436/11437 (b), 11438/11439 (c), 11440/11441 (d), 11442/11443 (e), 11444/11445 (f)
- **Queue:** `ecosystem_central.penny_task_queue` with `FOR UPDATE SKIP LOCKED`
- **Target throughput:** ~720 tasks/hr (12 workers × 60 tasks/hr)

### Heavy Mode: 70B Model-Parallel (distllama)
- **Models supported:**
  - Qwen2.5-72B / Llama-3-70B Q4_K_M (~40 GB) — **recommended**, 4-7 tok/s
  - Q5_K_M (~50 GB) — 3-5 tok/s
  - Q6_K (~60 GB) — **2.5-4 tok/s, ctx ≤ 4096, razor-thin VRAM (0.5-1.5 GB headroom/node)**
- **Software:** `distributed-llama` (distllama) — auto-discovers workers, shards layers
- **Main node:** Runs orchestrator on port 11450
- **Worker nodes:** Run `rllama` connecting to main
- **Context limit:** 4096 tokens for Q6_K (8192 risks OOM)

---

## Mode Switching (mutually exclusive)
```bash
# Switch to heavy mode (pauses all 12 7B workers)
systemctl stop penny-8k-worker-*   # on all 6 nodes
distllama --model <70B-Q4_K_M.gguf> --tokenize -t 2 --ctx 4096 --port 11450

# Switch back to default mode
pkill -f distllama; pkill -f rllama
systemctl start penny-8k-worker-*  # on all 6 nodes
```
- **Downtime:** ~45 seconds
- **7B workers are stateless** — just pull from queue on restart

---

## Honest Performance Expectations

| Model / Quant | VRAM Needed | tok/s (6 nodes) | First-token latency | Viability |
|---------------|-------------|-----------------|---------------------|-----------|
| 70B Q4_K_M | ~40 GB | **4-7** | 3-6 s | Batch ✅, Interactive ❌ |
| 70B Q5_K_M | ~50 GB | **3-5** | 4-8 s | Batch ✅ |
| 70B Q6_K | ~60 GB | **2.5-4** | 6-12 s | Batch only, fragile |
| 32B Q4_K_M | ~20 GB | **8-12** | 2-3 s | Batch ✅, Interactive borderline |
| 14B Q4_K_M | ~9 GB | **20-30** | 1-2 s | Interactive ✅ |

**Key bottlenecks:**
- Radeon 680M memory bandwidth: 102 GB/s LPDDR5X shared with CPU
- 70B Q4 = ~40 GB weights → ~6.7 GB/node → ~10 GB weight read/token/node
- Theoretical: 102/10 ≈ 10 tok/s/node; pipeline parallelism across 6 nodes → 4-7 tok/s aggregate
- Network (10 GbE = 1.25 GB/s) is **not** the bottleneck for Q4_K_M; becomes noticeable for Q6_K

---

## Router Logic (conceptual)
```python
def route(task):
    if task.model_tier == "heavy":       # needs 30B+ quality
        pause_7b_workers(all_nodes=True)
        result = call_distllama_70b(task)
        resume_7b_workers(all_nodes=True)
        return result
    else:                                # 7B is sufficient
        return enqueue_penny_task(task)
```
- Start with keyword/regex rules (prompt length, task type, agent origin)
- Can evolve to learned classifier on the 7B workers

---

## Cost Summary (6 nodes + 10 GbE)
| Item | Qty | Unit | Est. Total |
|------|-----|------|------------|
| Aoostar24-680m-a/b | 6 | $550-650 | **$3,300-3,900** |
| 8-port 10 GbE switch | 1 | $250-400 | **$250-400** |
| USB-C → 10 GbE adapters | 6 | $40-60 | **$240-360** |
| Cat6a cables | 7 | $5-10 | **$35-70** |
| **Total** | | | **$3,825-4,730** |

**Per-GB VRAM: ~$40-49/GB** — still cheaper than any single GPU with >48 GB VRAM.

---

## When to Use Each Mode

| Use Case | Mode |
|----------|------|
| MSV listing parsing, lead extraction, scam flags, email parsing | **Default (7B data-parallel)** |
| Nightly batch enrichment of 1,000+ items with 70B quality | **Heavy (70B Q4_K_M)** |
| Real-time agent callbacks, interactive chat | **Default (7B)** |
| Weekly deep analysis, complex reasoning | **Heavy (70B Q4_K_M)** |
| Daily 70B Q6_K interactive use | **Don't — buy RTX 6000 Ada 48GB ($6,800) or rent H100** |

---

## Deployment Checklist Additions (vs 4-node)
- [ ] Order 2 additional Aoostar units (same SKU)
- [ ] Upgrade switch to 8-port 10 GbE (XS708E or TL-SX1008)
- [ ] Order 6× USB-C → 10 GbE adapters (AQC111C chipset)
- [ ] BIOS config on 6 nodes (script via USB stick or ipmitool)
- [ ] Build llama.cpp once on node A, rsync binary to B-F
- [ ] Deploy distllama + rllama systemd units (heavy mode)
- [ ] Deploy 12× penny-8k systemd units (default mode)
- [ ] Test mode switch script (pause 7B → launch distllama → restore)
- [ ] Validate 70B Q4_K_M runs at 4-7 tok/s with ctx=4096
- [ ] Add VRAM > 15.5 GB alerts for heavy mode monitoring

---

## Comparison: 6-Node Aoostar vs Single Big GPU

| Factor | 6× Aoostar (pooled) | 1× RTX 6000 Ada 48GB |
|--------|---------------------|----------------------|
| **70B Q4_K_M throughput** | 4-7 tok/s | **60-80 tok/s** |
| **70B Q6_K throughput** | 2.5-4 tok/s | **40-55 tok/s** |
| **Context length** | 4096 (Q6_K) / 8192 (Q4) | 32k+ |
| **VRAM headroom** | 0.5-1.5 GB/node (Q6_K) | 8-16 GB |
| **7B volume throughput** | **720 tasks/hr** (12 workers) | 120 tasks/hr (2 workers) |
| **Capital cost** | $3,800-4,700 | $6,800 |
| **Power** | 720 W | ~300 W |
| **Best for** | **High-volume 7B + occasional 70B batch** | **Daily interactive 30B-70B** |

---

## References
- Full deployment plan: `/home/successbrian/workspace/AOOSTAR_6CLUSTER_PLAN.md` (to be created)
- 4-node predecessor: `references/aoostar-4node-cluster-plan.md`
- Aoostar bring-up: `references/aoostar-maco-bringup-pattern.md`
- distllama repo: https://github.com/b4rtaz/distributed-llama
- llama.cpp RPC: https://github.com/ggml-org/llama.cpp/tree/master/tools/rpc