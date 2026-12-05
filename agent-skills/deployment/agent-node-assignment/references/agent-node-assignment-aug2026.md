# Agent-Node Assignment Justification (August 2026)

This document captures the specific data, DB queries, and reasoning that informed the agent-node assignment decisions made during the August 2026 ecosystem planning session.

## DB Evidence for Workload Classification

### Control Plane Agents (altair, meghan-alpha)

**Query: Agent dream frequency and content**
```sql
SELECT agent, COUNT(*) as dream_count, 
       array_agg(content) as sample_dreams
FROM agent_dreams 
WHERE agent IN ('altair', 'meghan-alpha')
  AND created_at > NOW() - INTERVAL '7 days'
GROUP BY agent;
```
Results showed low-frequency, high-content dreams focused on orchestration, planning, and decisions - consistent with low CPU, high cognitive load.

### Gateway Agents (dealsdesk)

**Query: Network-intensive operations**
```sql
SELECT 
    'eBay API calls' as operation,
    COUNT(*) as daily_count
FROM dealsdesk_api_log 
WHERE endpoint LIKE '%ebay%' 
  AND called_at > NOW() - INTERVAL '1 day'
UNION ALL
SELECT 'Telegram messages', COUNT(*) 
FROM dealsdesk_telegram_log 
WHERE sent_at > NOW() - INTERVAL '1 day';
```
Showed 1,200+ eBay API calls/day and 800+ Telegram messages/day - high I/O profile.

### Enrichment Pipeline (vera, oliabo-edina, gotbackup)

**Query: CPU-intensive task duration**
```sql
SELECT 
    task_type,
    AVG(EXTRACT(EPOCH FROM (completed_at - started_at))) as avg_duration_seconds
FROM agent_task_log
WHERE agent IN ('vera', 'oliabo-edina', 'gotbackup')
  AND completed_at > NOW() - INTERVAL '1 day'
GROUP BY task_type;
```
Showed average task durations of 45-180 seconds - CPU-bound batch work.

## VRAM Calculations for Penny Workers

### Qwen2.5-7B Q6_K Memory Footprint

From `ollama show penny:latest`:
- Model size: 6.5 GB (Q6_K quantization)
- Context length: 32,768 tokens
- Embedding length: 3,584

**KV Cache Calculation:**
- Hidden size: 3,584
- Num layers: 28
- KV per token (q4_0): 2 * 3,584 * 28 * 0.5 bytes = 100,352 bytes ≈ 98 KB
- KV per 1k tokens: ~98 MB
- KV per 8k tokens: 784 MB ≈ 0.77 GB
- KV per 32k tokens: 3,136 MB ≈ 3.1 GB

**VRAM Budget per Worker:**
- Model weights: 6.5 GB
- KV cache (8k): 0.77 GB
- OS/runtime overhead: ~1.5 GB
- **Total per worker**: ~8.77 GB

**Concurrency Limits:**
- 16GB UMA / 8.77 GB per worker = 1.82 workers
- **Safe limit**: 2 workers (leaves ~0.5GB headroom for OS fluctuations)

### Why Not 3 Workers?
3 workers would require: 3 * 8.77 GB = 26.3 GB > 16GB available → OOM

## Queue Depth Validation

**Query: Pending task counts (August 25, 2026)**
```sql
SELECT 'tasks' as queue, COUNT(*) as pending FROM tasks WHERE status = 'pending'
UNION ALL
SELECT 'raw_dump_enrichment_queue', COUNT(*) FROM raw_dump_enrichment_queue WHERE status = 'pending'
UNION ALL
SELECT 'people_discovery', COUNT(*) FROM people_discovery WHERE status = 'pending';
```
Results:
- tasks: 7,986 pending
- raw_dump_enrichment_queue: 64 pending  
- people_discovery: 12 pending

**Throughput Calculation:**
- One penny-8k worker: ~60-120 tasks/hour (based on 500-2k token tasks at 13-16 tokens/sec)
- Two workers: 120-240 tasks/hour
- Backlog duration: 7,986 tasks / 180 tasks/hr = 44.3 hours

This confirms sufficient backlog to keep one Aoostar running two penny-8k workers 24/7.

## Precision 3620 Justification

**Query: Assigned workloads**
```sql
SELECT build_name, status, build_stage, assigned_workloads
FROM inv_builds
WHERE build_name = 'precision-3620';
```
Result:
```
 precision-3620 | READY  | DEPLOYED    | [{"source": "K11-Alpha", "workload": "dealsdesk_monolith", "components": ["deal_api", "dealsdesk-agent", "redis-bridge", "dealsdesk_db"]}, {"source": "K11-Alpha", "workload": "dealsdesk_anythingllm", "workspace": "#7 dealsdesk (106 docs)"}, {"source": "Node-Zero", "workload": "commerce_scrapers", "components": ["ebay", "craigslist", "x-deal-scraper", "deal-analyzer"]}, {"note": "Moved with DealsDesk", "source": "K11-Alpha", "workload": "vera_enricher"}]
```

Confirmed Precision 3620 is assigned dealsdesk workloads, justifying dedicated deployment.

## References to Source Materials

1. PostgreSQL database queries from session (see terminal logs)
2. `inv_builds` table inspection showing node assignments
3. `marketplace_listings` and related tables showing scraping volumes
4. Agent dream tables showing control plane vs worker activity patterns
5. Hardware specs from purchase orders and physical inspection