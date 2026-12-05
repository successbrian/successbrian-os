# maigret-enricher.service FAILED → vera Queue Starvation (Sep 5, 2026)

## Incident Summary
- **Problem**: `vera_enricher.vera_throughput` alert firing at 0. vera worker running (PID 6866) but 0 tasks processed.
- **Root cause**: `maigret-enricher.service` was in `failed` state. The vera queue (`people.tasks` with `task_type='vera_enrich' AND status='pending'`) was genuinely empty — 0 pending tasks.
- **Effect**: vera was correctly idle. The `restart_vera_worker` fix in `production_reactions.py` would NOT have solved this — restarting a running, correctly-idle worker does nothing.
- **Fix**: `sudo systemctl restart maigret-enricher.service` → PID 61651 active, 131 maigret tasks in_progress within 5 seconds.

## The Diagnostic Pattern
When any enrichment worker is **running but shows 0 throughput**, the question is: is the queue empty (upstream dead) or is the worker broken?

```bash
# Always check this FIRST — before touching the worker
systemctl list-units --type=service --state=failed

# Then check if the queue is actually empty
psql -U memory_writer -d people_unified -c "
  SELECT task_type, status, count(*)
  FROM people.tasks
  WHERE task_type IN ('vera_enrich','holehe_enrich','holehe_check','maigret_enrich')
  GROUP BY task_type, status
  ORDER BY task_type, status;
"
```

If the queue is empty (0 pending) AND upstream services are running, THEN the worker is correctly idle — find the upstream feeder.

## Enrichment Pipeline Dependency Chain (Sep 5, 2026)
```
MSV scrapers (running, 1,912 people enriched today)
     ↓ writes to people.people.msv_date
maigret_enrich (FAILED → restarted)
     ↓ social profiles → people.tasks maigret_enrich completed
     ↓
social_enrich + instagram_bio_scrape (304 + 21 pending, no dedicated workers running)
     ↓
vera_enrich (running, queue EMPTY — waiting for maigret to feed it)
     ↓ finds emails/phones via SearXNG + page fetch
holehe_email_check (3 instances running, processing)
     ↓ validates emails
email_outreach (SHUT DOWN 20+ days — Brian-level decision needed)
```

## Verification Queries
```sql
-- Is vera queue empty (true starvation) or is vera broken?
SELECT count(*) FROM people.tasks
WHERE task_type = 'vera_enrich' AND status = 'pending';
-- 0 = queue empty, NOT a vera failure

-- How many people need vera but haven't been queued?
SELECT count(*) FROM people.people
WHERE msv_date IS NOT NULL AND vera_result IS NULL;
-- 1,517,499 — huge backlog, just no queue task being created

-- Why? Check maigret completion rate
SELECT status, count(*) FROM people.tasks
WHERE task_type = 'maigret_enrich'
GROUP BY status;
-- pending: 32,238 | completed: 21,548 | in_progress: 131 | failed: 26 | not_found: 177

-- Is maigret actually running right now?
SELECT count(*) FROM people.tasks
WHERE task_type = 'maigret_enrich' AND status = 'in_progress';
-- 131 = YES (after restart)

-- Vera task history (all completed = queue fully drained)
SELECT status, count(*) FROM people.tasks
WHERE task_type = 'vera_enrich'
GROUP BY status;
-- completed: 578,430 | total: 688,145 | pending: 0 | in_progress: 0
```

## Key Insight
The **maigret → social enrichment → vera queue** handoff is a critical path. If `maigret-enricher.service` dies:
1. No new `maigret_enrich` tasks complete
2. No people satisfy the `EXISTS (SELECT 1 FROM people.tasks WHERE task_type IN ('maigret_enrich', ...) AND status = 'completed')` condition in `queue_vera_tasks.py`
3. Vera queue stays at 0
4. Vera worker runs but finds nothing to do

This is a **cascade failure**, not a vera failure. The `restart_vera_worker` reaction was wrong for this failure mode — the correct fix is `restart maigret-enricher.service`.

## Systemd Service Health Check (add to monitoring)
```bash
# Quick check — any failed services?
systemctl list-units --type=service --state=failed

# Specific enrichment services
systemctl status maigret-enricher.service vera_enricher.service holehe.service
```

Common enrichment service failures that cascade downstream:
- `maigret-enricher.service` → feeds vera queue
- `holehe.service` → validates emails, feeds outreach
- `social_enrich_*` services → feeds vera

## Lesson for production_reaction_engine
The `restart_vera_worker` fix function (`restart_vera_worker()` in `production_reactions.py`) sends HUP to the vera process. But when vera is running and queue-empty, HUPing it does nothing. The diagnostic step must check `systemctl list-units --type=service --state=failed` BEFORE accepting `restart_vera_worker` as the fix.

The fix that actually worked: `sudo systemctl restart maigret-enricher.service`.
