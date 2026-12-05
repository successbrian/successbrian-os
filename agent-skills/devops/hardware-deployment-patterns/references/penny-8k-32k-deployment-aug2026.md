# Penny 8k/32k Deployment Architecture (NEW — Aug 2026)

**When:** Deploying penny (Qwen2.5-7B-Q6_K) workers across Aoostar nodes with mixed context sizes.

---

## Node Topology

| Node | Workers | Config | Role |
|------|---------|--------|------|
| **Aoostar24-680M-A** | 2 × penny-8k | `--parallel 2 -c 8192` | **8k dedicated** (24/7) |
| **Aoostar24-680M-B** | 2 × penny-8k / 1 × penny-32k | `--parallel 2 -c 32768` | **Hybrid** (8k default, 32k on demand) |

---

## llama.cpp Server Config (Both Nodes)

### Aoostar24-680M-A (8k Dedicated)
```bash
llama-server \
  -m Qwen2.5-7B-Instruct-Q6_K.gguf \
  -c 8192 \
  -ngl 999 \
  --parallel 2 \
  --cont-batching \
  --cache-type-k q4_0 \
  --cache-type-v q4_0 \
  --temp 0.1 \
  --port 11434 \
  --host 0.0.0.0
```

### Aoostar24-680M-B (Hybrid)
```bash
llama-server \
  -m Qwen2.5-7B-Instruct-Q6_K.gguf \
  -c 32768 \
  -ngl 999 \
  --parallel 2 \
  --cont-batching \
  --cache-type-k q4_0 \
  --cache-type-v q4_0 \
  --temp 0.1 \
  --port 11434 \
  --host 0.0.0.0
```

---

## N8N Routing Logic

```
                    ┌─────────────────────┐
                    │   penny_task_queue  │
                    │  (PostgreSQL)       │
                    └──────────┬──────────┘
                               │
              ┌────────────────┴────────────────┐
              ▼                                 ▼
       ┌───────────────┐                 ┌───────────────┐
       │  8k Tasks     │                 │  32k Tasks    │
       │  (msv, lead,  │                 │  (ebay_full,  │
       │   email,      │                 │   datasheet,  │
       │   scam)       │                 │   multi_cmp)  │
       └───────┬───────┘                 └───────┬───────┘
               │                                 │
       ┌───────┴───────┐                 ┌───────┴───────┐
       ▼               ▼                 ▼               ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│ Aoostar #1   │ │ Aoostar #2   │ │ Aoostar #2   │ │  (wait)      │
│ 8k Worker 1  │ │ 8k Worker 1  │ │ 32k Worker 1 │ │              │
│ n_ctx=8192   │ │ n_ctx=8192   │ │ n_ctx=32768  │ │              │
└──────────────┘ └──────────────┘ └──────────────┘ └──────────────┘
       │               │               │
       └───────────────┴───────────────┘
                       │
                       ▼
            ┌─────────────────────┐
            │  Update Queue       │
            │  (done/failed)      │
            └─────────────────────┘
```

---

## Scheduler Logic (N8N Cron Every 1 Min)

```javascript
// Returns routing decision
const counts = $node["PostgreSQL"].json;
const c8k = counts.find(c => c.context_size === 8192)?.cnt || 0;
const c32k = counts.find(c => c.context_size === 32768)?.cnt || 0;

if (c8k > 0 && c32k > 0) {
    // Both queues have work - dispatch 8k to BOTH, 32k to Aoostar #2
    return { mode: 'both', dispatch8k: true, dispatch32k: true };
}
if (c8k > 0) {
    // Only 8k work - dispatch to BOTH nodes
    return { mode: '8k', dispatch8k: true, dispatch32k: false };
}
if (c32k > 0) {
    // Only 32k work - dispatch to Aoostar #2 only
    return { mode: '32k', dispatch8k: false, dispatch32k: true };
}
return { mode: 'idle', dispatch8k: false, dispatch32k: false };
```

---

## VRAM Usage (Confirmed)

| Node | Workers | Model | KV (q4_0) | Total |
|------|---------|-------|-----------|-------|
| **Aoostar #1** | 2× 8k | 2× 6.5 GB | 2× 0.77 GB | **14.5 GB** ✅ |
| **Aoostar #2 (8k mode)** | 2× 8k | 2× 6.5 GB | 2× 0.77 GB | **14.5 GB** ✅ |
| **Aoostar #2 (32k mode)** | 1× 32k | 1× 6.5 GB | 1× 3.1 GB | **9.6 GB** ✅ |

---

## penny Configuration (Locked)

| Parameter | Value |
|-----------|-------|
| **Model** | `Qwen2.5-7B-Instruct-Q6_K.gguf` |
| **Quantization** | Q6_K |
| **Context Window** | 8k (default) / 32k (on-demand) |
| **Temperature** | 0.1 (deterministic) |
| **KV Cache** | q4_0 |
| **Batching** | Continuous (`--cont-batching`) |
| **Parallel** | 2 (8k) / 1 (32k) |

---

## Source
- Session: 2026-08-26
- Node names: `Aoostar24-680M-A` (primary 8k), `Aoostar24-680M-B` (hybrid)
- Database: `penny_task_queue` in `ecosystem_central`
- N8N workflows: `penny-ingest-8k`, `penny-ingest-32k`, `penny-scheduler`, `penny-worker-8k-aoostar1`, `penny-worker-8k-aoostar2`, `penny-worker-32k-aoostar2`