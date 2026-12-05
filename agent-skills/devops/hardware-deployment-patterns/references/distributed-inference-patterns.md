# Distributed Inference Patterns on AMD iGPU Clusters (Sep 2026)

## Overview
Patterns for running model-parallel inference across multiple Aoostar24-680m nodes (Radeon 680M iGPU, 16 GB UMA each) using `distllama` and `llama.cpp RPC`.

## Software Options

### 1. distributed-llama (distllama) — PRIMARY
**Repo:** https://github.com/b4rtaz/distributed-llama
**Status:** Actively maintained, purpose-built for GGUF model sharding across machines.

**Architecture:**
- Main node runs `distllama` (orchestrator + HTTP server)
- Worker nodes run `rllama` (layer compute)
- Auto-discovery via TCP
- Layer-wise sharding (`--split-mode layer`)

**Commands:**
```bash
# Main node
distllama \
  --model /path/to/model.gguf \
  --tokenize \
  -t 2 \
  --ctx 4096 \
  --host 0.0.0.0 \
  --port 11450 \
  --split-mode layer \
  --n-gpu-layers 999 \
  --temp 0.1 \
  --batch 512 \
  --ubatch 512

# Worker nodes
rllama \
  --tokenize \
  -t 2 \
  --host <MAIN_IP> \
  --n-gpu-layers 999
```

### 2. llama.cpp RPC — FALLBACK
**Built into llama.cpp** (`tools/rpc`)

**Architecture:**
- RPC servers on each worker: `rpc-server -H 0.0.0.0 -p 50052 -m model.gguf --split-mode layer -ngl 999`
- Main runs `llama-server --rpc worker1:50052,worker2:50052...`

**Status:** More manual setup, but no external dependency.

## Model Fit Tables

### Q6_K Quantization (~60 GB for 70-72B)

| Model | Params | Q6_K Size | Per-Node (6 nodes) | Fits 16 GB UMA? | Headroom |
|-------|--------|-----------|-------------------|-----------------|----------|
| Qwen2.5-72B | 72B | ~60 GB | 10 GB weights + 3 GB KV + 2 GB act + 1.5 GB OS | ✅ Tight | ~0.5 GB |
| Llama-3.1-70B | 70B | ~60 GB | 10 GB weights + 3 GB KV + 2 GB act + 1.5 GB OS | ✅ Tight | ~0.5 GB |
| Llama-3.3-70B | 70B | ~60 GB | 10 GB weights + 3 GB KV + 2 GB act + 1.5 GB OS | ✅ Tight | ~0.5 GB |
| DeepSeek-R1-70B | 70B | ~65 GB | 10.8 GB weights + ... | ❌ No | — |

### Q4_K_M Quantization (~40 GB for 70-72B)

| Model | Params | Q4_K_M Size | Per-Node (6 nodes) | Fits 16 GB UMA? | Headroom |
|-------|--------|-------------|-------------------|-----------------|----------|
| Qwen2.5-72B | 72B | ~40 GB | 6.7 GB weights + 1.5 GB KV + 1 GB act + 1.5 GB OS | ✅ Comfortable | ~4.3 GB |
| Llama-3.1-70B | 70B | ~40 GB | 6.7 GB weights + 1.5 GB KV + 1 GB act + 1.5 GB OS | ✅ Comfortable | ~4.3 GB |

**Recommendation:** Q6_K for quality, Q4_K_M for safety margin. Both fit at 4k ctx.

## Network Requirements

| Interconnect | Bandwidth | Latency | Atlas Q6_K Tok/s | Notes |
|--------------|-----------|---------|------------------|-------|
| 2.5 GbE | 300 MB/s | ~50 µs | 1.5–3 | Bottleneck at Q6_K |
| **10 GbE** | **1.2 GB/s** | **~20 µs** | **2.5–4** | **Required for Q6_K** |
| USB4 (40 Gbps) | 5 GB/s | ~10 µs | 3–5 | If adapters available |

**Verdict:** 10 GbE switch mandatory for Q6_K. 2.5 GbE only viable for Q4_K_M.

## Mode Switching (Penny ↔ Atlas)

### Penny → Atlas (7B → 70B)
```bash
# 1. Stop all Penny workers (12 across 6 nodes)
for node in aoostar24-680m-{a,b,c,d,e,f}; do
  ssh "successbrian@$node" "systemctl stop penny-8k-worker-1 penny-8k-worker-2"
done

# 2. Start Atlas workers (rllama on b-f)
for node in aoostar24-680m-{b,c,d,e,f}; do
  ssh "successbrian@$node" "systemctl start atlas-rllama@main"
done

# 3. Start distllama on main (node a)
ssh successbrian@aoostar24-680m-a "distllama [flags...]"

# 4. Verify
curl http://aoostar24-680m-a:11450/completion ...
```

### Atlas → Penny (70B → 7B)
```bash
# 1. Kill distllama on main
ssh successbrian@aoostar24-680m-a "pkill -f distllama"

# 2. Stop Atlas workers
for node in aoostar24-680m-{b,c,d,e,f}; do
  ssh "successbrian@$node" "systemctl stop atlas-rllama@main"
done

# 3. Restart Penny workers
for node in aoostar24-680m-{a,b,c,d,e,f}; do
  ssh "successbrian@$node" "systemctl start penny-8k-worker-1 penny-8k-worker-2"
done
```

**Downtime:** ~45 seconds total.

## Router Logic (Task → Model)

```python
def route_task(task):
    # Atlas triggers (deep reasoning, quality gate)
    if any([
        task.requires_10_tier_scoring,
        task.requires_complex_schema(15+ fields),
        task.requires_entity_resolution(3+ sources),
        task.requires_scam_detection(7_classes),
        task.requires_vertical_schema_teaching(1_shot),
        task.requires_msv_canonicalization(3+ sources),
        task.requires_email_thread_extraction(4k_ctx),
        task.requires_competitive_synthesis(10+ sources),
        task.requires_financial_estimation(sparse_data),
    ]):
        return "atlas"  # Batch queue, weekly/on-demand
    
    # Shakespeare triggers (creative writing)
    if task.is_creative_writing:
        return "shakespeare"
    
    # Morpheus triggers (analysis)
    if task.is_analysis:
        return "morpheus"
    
    # Default: Penny (fast extraction)
    return "penny"
```

## Performance Expectations

| Model | Quant | Nodes | Context | Tok/s (est) | First Token | Best For |
|-------|-------|-------|---------|-------------|-------------|----------|
| Qwen2.5-7B | Q6_K | 1 | 8192 | 30-50 | <100ms | High-volume extraction |
| Qwen2.5-7B | Q6_K | 6 | 8192 | 320-400* | <100ms | Batch processing |
| Qwen2.5-72B | Q6_K | 6 | 4096 | 2.5-4 | 6-12s | Deep reasoning, quality gate |
| Qwen2.5-72B | Q4_K_M | 6 | 8192 | 4-7 | 4-8s | Safer margin |
| Llama-3.3-70B | Q6_K | 6 | 4096 | 2-3.5 | 8-15s | If Qwen unavailable |

*Data-parallel aggregate (12 workers)

## Pitfalls & Mitigations

| Pitfall | Mitigation |
|---------|------------|
| OOM at 8k ctx on Q6_K | Hard limit ctx=4096; alert at VRAM > 15.5 GB |
| Network bottleneck at 2.5 GbE | Use 10 GbE switch (XS708E / TL-SX1008) |
| Worker disconnect mid-job | systemd Restart=on-failure; health check endpoint |
| Model version drift | Pin GGUF hash in deployment; verify checksum |
| Mode switch race condition | Serialize with lock file in /tmp/atlas-mode.lock |
| VRAM fragmentation over time | Daily restart of Penny workers via cron |

## Monitoring

```bash
# Per-node VRAM
rocm-smi --showuse

# Per-node GPU temp
rocm-smi --showtemp

# Atlas health
curl -s http://aoostar24-680m-a:11450/health | jq .

# Queue depth (Penny)
psql -U successbrian -d ecosystem_central -c "SELECT COUNT(*) FROM penny_task_queue WHERE status='pending';"
```

## References
- distllama: https://github.com/b4rtaz/distributed-llama
- llama.cpp RPC: https://github.com/ggml-org/llama.cpp/tree/master/tools/rpc
- Aoostar 6-node cluster plan: `references/aoostar-6node-cluster-plan.md`
- Model fleet: `mlops/model-fleet` skill