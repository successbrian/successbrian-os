# Worker Health Audit — Cross-Reference Pattern

## When to use

Whenever enrichment throughput seems low, or when process lists show workers running but DB completions don't match expectations. This pattern catches the silent failure mode where workers consume CPU and DB resources but produce zero successful completions.

## The Pattern

### Step 1: Map running processes to worker types

```bash
ps aux | grep -E 'holehe|msv|thatsthem|vera_enrich|enrichment|searxng_worker'
```

Count processes by type. Look for what's running vs what should be running.

### Step 2: Query completions by worker_id in the last 24 hours

```sql
-- In people_unified database
SELECT 
  COALESCE(NULLIF(worker_id,''), 'no_worker') as worker,
  COUNT(*) as total_tasks,
  COUNT(*) FILTER (WHERE status IN ('done','completed')) as done,
  COUNT(*) FILTER (WHERE status = 'failed') as failed,
  ROUND(100.0 * COUNT(*) FILTER (WHERE status IN ('done','completed')) / NULLIF(COUNT(*), 0), 1) as success_rate
FROM people.tasks
WHERE completed_at >= NOW() - INTERVAL '24 hours'
GROUP BY worker_id
ORDER BY done DESC;
```

### Step 3: Interpret results

- **0% success rate with high task count** → worker is broken. Kill and debug.
- **NULL worker_id with completions** → tasks completing without worker attribution (may be older scripts, or tasks that don't tag worker_id).
- **High success rate with throughput** → healthy (e.g., holehe, vera).

### Step 4: For suspected dead workers, check per-task-type error rate

```sql
SELECT 
  task_type,
  COUNT(*) as total,
  COUNT(*) FILTER (WHERE status IN ('done','completed')) as succeeded,
  COUNT(*) FILTER (WHERE status = 'failed') as failed,
  ROUND(100.0 * COUNT(*) FILTER (WHERE status = 'failed') / 
    NULLIF(COUNT(*) FILTER (WHERE status IN ('done','completed','failed')), 0), 1) as error_rate_pct
FROM people.tasks
WHERE task_type LIKE 'msv%'  -- or the suspect task type
GROUP BY task_type;
```

## MSV Pipeline Specifics (as of Aug 2026)

Three distinct MSV pipelines exist — they are NOT interchangeable:

| Pipeline | task_type | Total Tasks | Done | Failed | Error Rate |
|----------|-----------|-------------|------|--------|------------|
| Old (dead) | `msv_enrich` | 679,885 | 21,900 | 208,414 | 90.5% |
| Old lookup (dead) | `msv_lookup` | 1,871,036 | 653 | 115,567 | 99.4% |
| New (should work) | `verified_msv_enrich` | 1,543,396 | 4,616 | 2 | 0.04% |

**Key insight:** The `verified_msv_enrich` pipeline has near-zero error rate — when scrapers complete tasks, the data is good. The problem is at the scraper execution layer, not the pipeline logic. Common failure modes for verified_msv scrapers:

1. **Cloudflare blocks** — MSV site added bot detection. Scrapers get 200 OK with challenge page, pipeline detects it as a non-error response but no data extracted.
2. **DOM selector staleness** — MSV changed their HTML structure. Scrapers parse wrong elements, get empty results.
3. **IP rate limiting** — Too many requests from same IP triggers 429 or silent throttling.
4. **Firefox profile corruption** — msv_scraper_firefox.py uses browser instances; stale profiles can cause silent failures.

## Real Incident: Aug 8, 2026 — 12 MSV Workers at 0% Success

**Detection:** Worker health audit showed 4 `msv-scraper-*` workers processed 2,408 tasks in 24 hours with 0 completions, 2,407 failures.

**Process list confirmed 12 running MSV processes:**

| Group | Count | PIDs |
|-------|-------|------|
| msv_scraper.py | 4 | 27329, 27839, 28443, 28974 |
| msv_scraper_firefox.py | 4 | 27513, 28206, 28663, 29128 |
| verified_msv_scraper.py | 4 | 57600, 59158, 59230, 59583 |

All running since Aug 04-07. Total: 12 processes, 0% success rate.

**Healthy workers (for comparison):**

| Worker | Throughput (24h) | Success Rate |
|--------|-----------------|--------------|
| holehe_enrich | 50,052 (2,085/hr) | 100% |
| vera_enrich | 29,133 (1,214/hr) | 100% |
| qwen2.5_task | 8,779 (366/hr) | ~77% |
| searxng_name_search | 2,192 (91/hr) | ~100% |

**Resolution:** Kill 8 dead scrapers (msv_scraper + msv_scraper_firefox), keep verified_msv_scraper ×4 for debugging with enrichment specialist pairing. Redirect freed CPU to +2 holehe turbo and +2 vera enricher.

**Huddle session:** @session:default/2026-08-08_altair_vs_enrichment_specialist

## Throughput Trend Analysis

To detect acceleration or degradation over time:

```sql
SELECT 
  DATE(completed_at) as day,
  COUNT(*) as completed,
  ROUND(COUNT(*)::numeric / 24, 0) as per_hour
FROM people.tasks
WHERE status IN ('done', 'completed')
  AND completed_at >= NOW() - INTERVAL '7 days'
GROUP BY DATE(completed_at)
ORDER BY day;
```

**Caution:** Stated throughput numbers are often wrong. Always query live data. In Aug 2026, stated throughput was "100/hr" but actual was 3,900/hr — a 40x discrepancy. The pipeline had 5x'd throughput in 7 days without anyone noticing.

### Aug 2026 Trend Data

| Date | Completed | Rate/hr |
|------|-----------|---------|
| Aug 01 | 16,637 | 693 |
| Aug 02 | 32,478 | 1,353 |
| Aug 03 | 30,770 | 1,282 |
| Aug 04 | 45,144 | 1,881 |
| Aug 05 | 55,225 | 2,301 |
| Aug 06 | 54,013 | 2,251 |
| Aug 07 | 82,311 | 3,430 |
| Aug 08 | ~36,277 | ~3,600 |

Steady 5x improvement over 7 days. If MSV scrapers were working, Aug 07-08 would be even higher.

## Database Location

The enrichment pipeline lives in the **`people_unified`** PostgreSQL database, NOT `ecosystem_central`. The main table is `people.tasks`. Connect via:

```bash
psql -h 127.0.0.1 -U postgres -d people_unified
```

`ecosystem_central` contains huddle logging, agent messages, ecosystem KPIs — but NOT enrichment task data.

## Pipeline Health Summary Query

Single query to get the full picture:

```sql
SELECT 
  COUNT(*) as total_tasks,
  COUNT(*) FILTER (WHERE status = 'pending') as pending,
  COUNT(*) FILTER (WHERE status IN ('done','completed')) as done,
  COUNT(*) FILTER (WHERE status IN ('processing','in_progress')) as in_progress,
  COUNT(*) FILTER (WHERE status IN ('failed','error','cancelled','blocked','not_found')) as failed_or_cancelled,
  ROUND(100.0 * COUNT(*) FILTER (WHERE status = 'pending') / COUNT(*), 1) as pct_pending
FROM people.tasks;
```
