# Task Reporting Pattern (A2A Operations Backbone)

## Vision

Every script, cron job, and daemon posts a structured completion report when it finishes. These accumulate in the event bus. Lyra reads the table periodically, computes hourly/daily averages, and flags anomalies.

This moves A2A from a chat bus to the operations backbone. Day-by-day comparison reveals what broke, what's slow, and what's normal.

## Architecture — Two Tables

The system has two complementary stores:

### 1. Event Bus: `public.scrape_logs` (Primary)

This is the **canonical event store**. Vera already posts detailed run reports here (185 runs/day in production). The schema is generic (node, level, event, payload JSONB, timestamp) and accepts any structured payload.

Events use the naming convention `agent_name:task_type` (e.g., `vera_enricher_run`, `test-scout:lead_discovery`).

**Already using this table (production, Jun 2026):**
- `vera_enricher` — 185 runs/day with full per-person enrichment results (person_id, emails_found, score delta, duration, errors)
- `holehe_social_finder` — 246 run_start + batch_complete events/day
- `people_social_finder` — 77 run_start + batch_complete events/day

**Payload format (Vera's convention):**
```json
{
  "agent": "Vera_Enricher",
  "node": "k11-alpha",
  "completed": 5,
  "errored": 0,
  "duration_seconds": 30.5,
  "started_at": "2026-06-15T17:01:52",
  "finished_at": "2026-06-15T17:02:21",
  "seeded_tasks": 50,
  "claimed_tasks": 5,
  "results": [{ "person_id": 61977, "emails_found": [], "duration_seconds": 8.567, ... }]
}
```

### 2. Columnar Store: `ops.task_reports` (Aggregation)

Mirrors the same data with typed columns for fast aggregation queries — items_found, items_processed, errors, duration_seconds as native integers/floats. Used by Lyra for daily averages.

## Reporter Wrapper

File: `/home/successbrian/.hermes/profiles/altair/scripts/task_reporter.py`

```python
from task_reporter import report

# At the end of any script:
report(agent_name="scout-ai", task_type="lead_discovery",
       status="complete", items_found=12, items_processed=15,
       duration_seconds=142, result={"source": "reddit", "names": ["John"]})
```

**Dual write:** The reporter writes to BOTH `public.scrape_logs` (event bus) and `ops.task_reports` (columnar aggregation) in one call. This way Vera's existing scrape_logs entries coexist with new standardized reports.

Also supports `to_a2a=True` to broadcast on the A2A hub for real-time awareness (currently opt-in).

CLI mode:
```bash
python3 task_reporter.py agent_name task_type [items_found] [status]
```

## Lyra Daily Aggregation

File: `/home/successbrian/.hermes/profiles/altair/scripts/lyra_daily.py`

```bash
cd /home/successbrian/.hermes/profiles/altair/scripts
python3 lyra_daily.py
```

What it does:
1. Queries `scrape_logs` for today's events (excluding `run_start` events — only completion reports)
2. Groups by agent + task type — runs, found, processed, errors, avg duration
3. Compares against yesterday's averages from the same table
4. Flags anomalies:
   - Zero found (yesterday found N, today 0 → scraper probably broken)
   - Run count dropped by 50%+ (process crashed mid-day)
   - Error spike (>3× yesterday's average)
   - Silent agent (had runs yesterday, zero today → dead)
5. Posts its own aggregation as a task report for Lyra's own record

## Wired Scripts (as of Jun 15, 2026)

- `maigret_enricher.py` — reports social discovery cycles (enriched count, no_results count, duration)
- `lyra_daily.py` — reports its own aggregation results

## Vera's Existing Reports (already in scrape_logs)

Vera enriches in batches of 5 people, each taking ~30-60 seconds. Each run posts a detailed JSON payload with per-person breakdowns. Lyra can already aggregate these:

```sql
SELECT timestamp::date as day, (payload->>'completed')::int as completed,
       (payload->>'errored')::int as errored
FROM public.scrape_logs
WHERE event = 'vera_enricher_run' AND payload ? 'completed';
```

**Why this matters for training data:** Vera's payloads contain the full enrichment pipeline — SearXNG queries, web bios found, score changes, duration per person. These are excellent examples of structured tool-use workflows if we want to train Vera-specific behavior.

## Adding a New Script — Two Lines

```python
from task_reporter import report

# ... script does its work ...
report(agent_name="scout-ai", task_type="lead_discovery",
       items_found=12, duration_seconds=142)
```

The reporter handles DB connection, JSON serialization, and dual-table insert. No schema knowledge needed.

## Future

- Wire into scout cron jobs (14 scouts × 12 cycles/day = 168 reports/day)
- Wire into vera enricher directly (already in scrape_logs, just needs standardized fields)
- Wire into YouTube scraper, pipeline-247.sh
- Add A2A broadcast for real-time anomaly alerts to Meghan
- Add weekly trends (compare this Monday vs last Monday)
- Add a daily digest posted to a private channel
