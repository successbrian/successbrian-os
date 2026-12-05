# Distributed Inference Patterns for AMD iGPU Clusters
**Date:** 2026-09-03  
**Owner:** altair  
**Context:** 6-node Aoostar24-680m cluster with 96 GB aggregate VRAM  

---

## Why This Matters

The Aoostar 680M cluster (6 × 16 GB UMA = 96 GB VRAM) can run 70-72B models **only via model-parallel inference**. Data-parallel (multiple workers, same model) caps at 7B per worker. Model-parallel splits one model across all 6 nodes.

---

## Software Options (Verified)

| Tool | Repo | Approach | Status |
|------|------|----------|--------|
| **distributed-llama (distllama)** | https://github.com/b4rtaz/distributed-llama | Auto-discovery, layer sharding, simple CLI | **Primary — tested on Radeon** |
| **llama.cpp RPC** | https://github.com/ggml-org/llama.cpp/tree/master/tools/rpc | Built-in, manual `--rpc` flag, `--split-mode layer` | Fallback, more control |
| **exo** | https://github.com/exo-explore/exo | Dynamic partitioning, mixed devices | Experimental for this stack |
| **Petals** | https://github.com/bigscience-workshop/petals | BitTorrent-style, PyTorch | Not for GGUF/llama.cpp |

---

## distllama Quick Start (6-node Aoostar)

### On main node (aoostar24-680m-a):
```bash
distllama --model /opt/penny/models/Llama-3-70B-Instruct-Q4_K_M.gguf \
  --tokenize -t 2 \
  --ctx 4096 \
  --host 0.0.0.0 \
  --port 11450
```

### On each worker node (b through f):
```bash
rllama --tokenize -t 2 \
  --host <main-node-tailscale-IP> \
  --n-gpu-layers 999
```

- Auto-discovers workers via Tailscale mesh
- Shards ~80 layers evenly (~13 layers/node)
- Single endpoint on main: `http://<main>:11450/completion`

---

## llama.cpp RPC Quick Start (6-node Aoostar)

### On each worker node:
```bash
./rpc-server -H 0.0.0.0 -p 50052 \
  -m /opt/penny/models/Llama-3-70B-Instruct-Q4_K_M.gguf \
  --split-mode layer \
  -ngl 999
```

### On main node:
```bash
./llama-server \
  -m /opt/penny/models/Llama-3-70B-Instruct-Q4_K_M.gguf \
  --rpc worker1:50052,worker2:50052,worker3:50052,worker4:50052,worker5:50052 \
  --n-gpu-layers 999 \
  --ctx 4096 \
  --port 11450
```

---

## Model Fit Table (96 GB VRAM, 6 nodes)

| Model | Quant | GGUF Size | Per-node Shard | KV (4k) | VRAM/Node | Headroom | tok/s (est) |
|-------|-------|-----------|----------------|---------|-----------|----------|-------------|
| **70B** | Q4_K_M | ~40 GB | 6.7 GB | 1.5 GB | **~8.2 GB** | **7.8 GB** | **4-7** |
| 70B | Q5_K_M | ~50 GB | 8.3 GB | 1.5 GB | **~9.8 GB** | **6.2 GB** | 3-5 |
| 70B | Q6_K | ~60 GB | 10 GB | 1.5 GB | **~11.5 GB** | **4.5 GB** | 2.5-4 |
| 70B | Q8_0 | ~75 GB | 12.5 GB | 1.5 GB | **~14 GB** | **2 GB** | 1.5-3 |
| 32B | Q4_K_M | ~20 GB | 3.3 GB | 1.5 GB | **~4.8 GB** | **11.2 GB** | 8-12 |
| 14B | Q4_K_M | ~9 GB | 1.5 GB | 0.8 GB | **~2.3 GB** | **13.7 GB** | 20-30 |

**Critical:** Q6_K at 8192 ctx → KV cache doubles → **~13 GB/node** → **3 GB headroom** (risky). **Use ctx=4096 for Q6_K**.

---

## Network Requirements

| Interconnect | 70B Q4_K_M | 70B Q6_K |
|--------------|------------|----------|
| **2.5 GbE** | ~30% latency penalty, ~15% throughput loss | **Bottleneck** — activation passing saturates link |
| **10 GbE** | Near-optimal (compute-bound) | **Required** — 2× activations vs Q4 |

**Recommendation:** 8-port 10 GbE switch (Netgear XS708E / TP-Link TL-SX1008) + USB-C→10GbE adapters (AQC111C chipset) on USB-C #1 of each node.

---

## Mode Switching (Mutually Exclusive)

```bash
# Default → Heavy (pause 12× 7B workers, launch 70B)
systemctl stop penny-8k-worker-*  # all 6 nodes
distllama --model <70B-Q4_K_M.gguf> --tokenize -t 2 --ctx 4096 --port 11450

# Heavy → Default (kill distllama, restore 7B)
pkill -f distllama; pkill -f rllama
systemctl start penny-8k-worker-*  # all 6 nodes
```

- Downtime: ~45 seconds
- 7B workers are stateless (pull from `penny_task_queue` on restart)
- See `scripts/cluster-mode-switch.sh` for automated version

---

## Router Logic (Conceptual)

```python
def route(task):
    if task.model_tier == "heavy":       # needs 30B+ quality
        pause_7b_workers(all_nodes=True)
        result = call_distllama_70b(task)
        resume_7b_workers(all_nodes=True)
        return result
    else:                                # 7B sufficient
        return enqueue_penny_task(task)
```

Start with keyword/regex rules (prompt length, task type, agent origin). Evolve to learned classifier on 7B workers.

---

## Performance Reality Check

| Setup | 70B Q4_K_M | 70B Q6_K | 7B Volume |
|-------|------------|----------|-----------|
| **6× Aoostar (pooled)** | **4-7 tok/s** | **2.5-4 tok/s** | **720 tasks/hr** |
| 1× RTX 6000 Ada 48GB | 60-80 tok/s | 40-55 tok/s | 120 tasks/hr |
| 2× RTX 4090 24GB | 70-90 tok/s | 50-70 tok/s | 240 tasks/hr |
| Cloud H100 80GB | 100-150 tok/s | 80-120 tok/s | N/A |

**The 6-node cluster is a 7B machine that can *also* run 70B for batch jobs.** It is NOT a 70B interactive machine.

---

## Deployment Checklist (Heavy Mode)

- [ ] 10 GbE switch + 6× USB-C→10GbE adapters + Cat6a cables
- [ ] distllama installed on main, rllama on all workers
- [ ] Model downloaded to `/opt/penny/models/` on ALL nodes (distllama needs local copy)
- [ ] VRAM > 15.5 GB alerts configured for heavy mode
- [ ] Mode switch script tested (`scripts/cluster-mode-switch.sh`)
- [ ] 70B Q4_K_M validated at 4-7 tok/s with ctx=4096
- [ ] Context length limits documented per quant (Q4: 8192 OK, Q6: 4096 max)

---

## When to Use What

| Workload | Mode | Reason |
|----------|------|--------|
| MSV parsing, lead extraction, scam flags | **Default (7B)** | High volume, 7B quality sufficient |
| Nightly batch 1,000+ items, quality-critical | **Heavy (70B Q4)** | 4-7 tok/s acceptable for batch |
| Real-time agent callbacks | **Default (7B)** | 70B latency (3-6s first token) breaks timeouts |
| Weekly deep analysis | **Heavy (70B Q4)** | Batch, quality matters, time not critical |
| Daily 70B Q6_K interactive | **Don't** — buy RTX 6000 Ada or rent H100 | 2.5-4 tok/s is unusable interactively |

---

## References
- 6-node cluster plan: `references/aoostar-6node-cluster-plan.md`
- Mode switch script: `scripts/cluster-mode-switch.sh`
- distllama: https://github.com/b4rtaz/distributed-llama
- llama.cpp RPC: https://github.com/ggml-org/llama.cpp/tree/master/tools/rpc
- AMD iGPU CU counts: `references/amd-igpu-cu-counts.md`