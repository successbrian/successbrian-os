# Sep 2026 Fallback Chain Composition & Throughput

## Current Active Chain (Sep 5, 2026 — verified via `hermes fallback list`)

```
Primary: nvidia/nemotron-3-ultra-550b-a55b:free  (via kilocode)
Fallback chain (8 entries):
  1. ollama/qwen2.5:7b  [http://localhost:11434/v1]
  2. kilocode/kilo-auto/free
  3. kilocode/nvidia/nemotron-3-ultra-550b-a550b:free
  4. kilocode/nvidia/nemotron-3-super-128k:free
  5. kilocode/nvidia/nemotron-3.5-lightning:free
  6. kilocode/poolside/laguna-s-2.1:free
  7. kilocode/minimax/minimax-m3:free
  8. kilocode/minimax/minimax-m2.7:free
```

### Chain evolution

1. **Pre-Sep 4**: Primary was `deepseek/deepseek-v4-pro` with kilocode + Ollama fallbacks
2. **Sep 4 19:34** (auto-fixer run): `free_fallback_refresh.py` updated altair's chain to: `kilo-auto/free → nemotron-3-ultra-550b → nemotron-3-super → nemotron-3.5-lightning → laguna-s-2.1 → minimax-m3 → minimax-m2.7`
3. **Sep 5 20:02-21:32** (ongoing tuning): Ollama qwen2.5:7b injected at position #1, primary promoted from `kilo-auto/free` to `nvidia/nemotron-3-ultra-550b-a55b:free`

### Models to avoid (Sep 2026)

| Model | Issue | Source |
|---|---|---|
| `stepfun/step-3.7-flash:free` | Returns 503 Service Unavailable | deepseek_balance_check.json |
| `deepseek-chat`, `deepseek-v4-pro` | HTTP 401 auth_failed (key deprovisioned) | deepseek_balance_check.json |
| `thinkingmachines/inkling:free` | Rate-limited ~500 req/day | free-llm-routing pitfall #10 (Aug 29) |
| `nvidia/nemotron-3-super-120b-a12b:free` | Requires payment/auth despite :free tag | free-llm-routing pitfall #10 (Aug 29) |
| `google/gemma-4-26b-a4b:free` | Not in active chain — unverified | — |

## Throughput Impact: DeepSeek → Free Providers (Sep 5, 2026)

### Methodology

Compare hourly task completion rates before/after migration:

```sql
SELECT date_trunc('hour', completed_at) as hour,
       task_type,
       COUNT(CASE WHEN status='completed' THEN 1 END) as completions
FROM people.tasks
WHERE task_type IN ('msv_enrich','holehe_enrich','vera_enrich','qwen3.6_task')
  AND completed_at >= '2026-09-01 00:00:00'
GROUP BY date_trunc('hour', completed_at), task_type
ORDER BY hour;
```

### Results

| Pipeline | Pre-Migration (Sep 1-2) | Post-Migration (Sep 5) | Impact |
|---|---|---|---|
| **MSV enrichment** | ~8,500/hr completions | ~3,000-3,500/hr | ~58% drop |
| **Holehe enrichment** | ~500/hr completions | ~50-100/hr, 27,982 pending backlog | ~85% drop |
| **Vera enrichment** | ~50/hr batch | 79 batch on Sep 5, 0 pending | Batch-based, stable |
| **qwen3.6_task** | ~150/hr completions | 0 since Sep 5 14:08, 70 pending | Stalled |
| **Social enrichment** | Variable | 6 total, 0 pending | Minimal |

### Root cause analysis

- **LLM-dependent tasks** (holehe_enrich, qwen3.6_task): Throughput drop is from free model inference speed. `nvidia/nemotron-3-ultra-550b-a55b:free` processes ~50-100 tasks/hour vs DeepSeek's ~500/hour for complex extraction.
- **MSV scrapers** (non-LLM): Throughput drop is from Cloudflare/WAF defense escalation, not provider change. These scrapers don't use LLM calls.
- **Vera enricher**: Unaffected — runs in batch mode with its own worker process, not dependent on per-call LLM latency.

### System load comparison

| Metric | Crisis Peak (Sep 4) | Normal (Sep 5) | Trend |
|---|---|---|---|
| Load average (1m) | 54.84 | 30.31 | ↓ 45% |
| Disk usage | 89% | 62% | ↓ 27% |
| Memory | — | 43/90 GiB | Stable |
| All services | 3 failed | 0 failed | Recovered |

## Verification commands

```bash
# Check current fallback chain
hermes fallback list

# Check DeepSeek hard stop
cat ~/.hermes/profiles/altair/scratch/deepseek_balance_check.json

# Check residual DeepSeek calls in logs
grep "DeepSeek HTTP 402" /var/log/syslog | tail -5

# Check task throughput (last 24h)
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -F '|' -c "
SELECT date_trunc('hour', completed_at) as hour,
       task_type,
       COUNT(CASE WHEN status='completed' THEN 1 END) as completions,
       COUNT(CASE WHEN status='pending' THEN 1 END) as pending
FROM people.tasks
WHERE created_at >= NOW() - INTERVAL '24 hours'
  AND task_type IN ('vera_enrich','msv_enrich','holehe_enrich','qwen3.6_task')
GROUP BY date_trunc('hour', completed_at), task_type
ORDER BY hour DESC;"

# Check all 39 profiles use kilocode (none use DeepSeek)
python3 -c "
import yaml, os
for p in sorted(os.listdir('/home/successbrian/.hermes/profiles')):
    cfg = yaml.safe_load(open(f'/home/successbrian/.hermes/profiles/{p}/config.yaml'))
    model = cfg.get('model', {})
    prov = model.get('provider', 'none')
    print(f'{p}: {prov}')
"
```
