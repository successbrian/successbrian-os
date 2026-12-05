# Pipeline Stall Patterns — Aug 31, 2026

## Incident Summary

Multiple production alerts fired simultaneously after the weekend:
- `revenue_hour = 0.0` (CRITICAL)
- `leads_produced_hour = 0` (CRITICAL)
- `msv_lookup_throughput = 425` (far below 2,708 target)
- `vera_throughput = 0` (queue empty)

## Root Cause #1: Revenue Metric Doesn't Exist Where Expected

The `production_reaction_engine` config referenced `revenue.revenue_hour` as a table.
It doesn't exist. The actual source is a row in `production_hourly`:

```sql
-- production_hourly contains MULTIPLE pipeline/metric combinations
-- Alert fires on this specific row:
WHERE pipeline_name = 'revenue' AND metric_name = 'revenue_hour'

-- NOT a separate revenue.revenue_hour table
```

**Fix direction:** Update production_reaction_engine config to query `production_hourly`
where `pipeline_name = 'revenue'` and `metric_name = 'revenue_hour'`.

## Root Cause #2: SearXNG Query Queue Empty Since Aug 28

```
pipeline.searxng_query_queue (ecosystem_central):
  done:    69,265
  failed:   1,803
  pending:      0  ← last entry Aug 28 15:49
  running:      0
```

The `lead_scraper` worker and `searxng-results-bridge` are running but have
nothing to process. The pipeline is starved.

**Source of the starvation:** The queue was drained Aug 28 and nothing refilled it.
All campaigns (oliabo_dallas, oliabo_fresno, oliabo-edina, etc.) are done or failed.

## Root Cause #3: general_scout_deploy.py Doesn't Feed the Queue

The `general-scout-searxng` cron job runs `scripts/general_scout_deploy.py` — but
that script:
1. Runs SearXNG searches directly via `searxng_search.py`
2. Counts hits from the output
3. Updates `scouts.scout` status
4. **Never writes to `pipeline.searxng_query_queue`**

Result: The job "succeeds" with 18 hits but those hits are never processed.

## Root Cause #4: Discovery Swarm Writes to people.people, Not oliabo_leads

`people_discovery_swarm.service` IS finding leads (9,754 people added in last hour).
But it inserts directly into `people.people` with NO task creation:

```
people.people (new, last hour): 9,754
  source: people_discovery_swarm: 38,925 (cumulative)
  source: chicago_search: 7,629
  source: nashville_search_npi: 6,868
  ...

oliabo_leads.last_entry: 2026-08-30 08:08 (26+ hours ago)
```

The bridge from new `people.people` rows → enrichment tasks is broken.

## Root Cause #5: Vera Queue Unfillable — Candidate Gate Broken

Vera `queue_vera_tasks.py` candidate query requires:
- `msv_lookup/enrich` completed ✓ (millions done)
- `social_enrich` OR `maigret_deep` completed → **0 people**

```
social_enrich: 304 pending, 0 completed  ← no worker running
maigret_deep:  13 completed, 4 failed   ← near-zero completion
vera candidates (query result): 0
```

Vera cycles 5x faster after throttle fix, but queue never refills because the
social_enrich path is dead.

## Root Cause #6: Vera Enricer Exits After 5 Empty Cycles

Vera script has:
```python
MAX_CONSECUTIVE_EMPTY = 5  # exit after N cycles with no work
```

With `--sleep 300` (5 min), this means:
- Queue empty → 5 cycles × 5 min = 25 min → exit
- systemd `Restart=always` → restart
- Queue still empty → repeat

**The fix applied:** Changed systemd unit `--sleep 300 → 60`, `--max-queries 4 → 10`
- Cycle now exits after 5 × 1 min = 5 min (vs 25 min)
- Throughput when queue does refill: ~10 results/60s vs 3 results/300s = **5x faster**

## Root Cause #7: Holehe Turbo Exits Per-Batch

`holehe-turbo-vera.service` runs a batch then exits. Last run:
```
6 tasks, 11 platforms found, 9 rate-limited → ~2-3 valid completions
```
Then systemd restarts it. Throughput: ~52 valid completions/hour.

503,568 `holehe_enrich` tasks pending with no path to reduction.

## Key Database Coordinates

| What | DB | Table/Column | Last Activity |
|------|----|--------------|--------------|
| Revenue alert | `ecosystem_central` | `production_hourly` (pipeline='revenue') | Aug 31 13:00 |
| Lead intake | `lead_scraper` | `oliabo_leads` | Aug 30 08:08 |
| SearXNG queue | `ecosystem_central` | `pipeline.searxng_query_queue` | Aug 28 15:49 |
| SearXNG results | `ecosystem_central` | `pipeline.searxng_results` (325K processed) | Aug 28 |
| New people | `people_unified` | `people.people` | Aug 31 17:34 (9,754/hr) |
| Vera candidates | `people_unified` | `people.tasks` (vera_enrich) | 0 candidates |
| social_enrich | `people_unified` | `people.tasks` | 304 pending, 0 completed |
| Holehe pending | `people_unified` | `people.tasks` | 503,568 |
| MSV pending | `people_unified` | `people.tasks` (verified_msv_enrich) | 1,531,738 |

## The Anti-Pattern: Monitoring Measures Task Completion, Not Data Flow

This is a recurring failure mode (also seen in MSV write-path Aug 26):

| System | What Monitored | Reality |
|--------|---------------|---------|
| MSV (Aug 19-25) | `people.tasks` completed | All writes silently dropped |
| SearXNG bridge | `processed=true` count | All 325K results processed but stale |
| Vera | `pending` count | Queue empty, no refill path |
| Holehe | Task completion count | 52 valid/hr but 503K backlog |
| general_scout | Job success (exit 0) | Hits counted, never processed |

**Rule:** Every pipeline stage needs a "write-path spot-check" that counts actual
INSERTs to downstream tables — not task transitions, not exit codes.

## Alert Verification Checklist (use before escalating to Brian)

```sql
-- 1. Revenue metric source
SELECT metric_value, target_value, hour_bucket
FROM production_hourly
WHERE pipeline_name = 'revenue' AND metric_name = 'revenue_hour'
ORDER BY hour_bucket DESC LIMIT 3;

-- 2. Lead intake aliveness
SELECT max(created_at) as last_lead, count(*) FILTER (WHERE created_at > now()-interval '1 hour') as last_hour
FROM lead_scraper.oliabo_leads;

-- 3. SearXNG queue
SELECT status, count(*) FROM ecosystem_central.pipeline.searxng_query_queue GROUP BY status;

-- 4. Vera candidates
SELECT count(*) FROM (
    SELECT DISTINCT t.person_id FROM people.tasks t
    WHERE t.task_type IN ('msv_lookup','msv_enrich') AND t.status = 'completed'
      AND EXISTS (SELECT 1 FROM people.tasks t2 WHERE t2.person_id=t.person_id AND t2.task_type IN ('maigret_deep','social_enrich') AND t2.status='completed')
      AND NOT EXISTS (SELECT 1 FROM people.tasks t2 WHERE t2.person_id=t.person_id AND t2.task_type='vera_enrich' AND t2.status IN ('pending','in_progress','completed'))
) x;

-- 5. social_enrich completion
SELECT status, count(DISTINCT person_id) FROM people.tasks
WHERE task_type = 'social_enrich' GROUP BY status;
```
