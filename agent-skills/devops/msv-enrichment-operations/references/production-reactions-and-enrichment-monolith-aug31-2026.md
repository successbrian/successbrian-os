# production_reactions.py Bugs + enrichment-monolith Crash (Aug 31, 2026)

## 1. production_reactions.py: Wrong Diagnostic Queries

The script's fix functions use table/column names that don't match the live schema.

### check_email_pipeline (WRONG)
```python
# Script does:
SELECT count(*) FROM people.pipelines
WHERE pipeline IN ('oliabo_edina','oliabo_fresno',...)
  AND status IN ('prospect','enriched','hot','contacted')
```
**Problem**: Returns 0 even when records exist — because all oliabo pipeline records are `suspect` status, not `enriched`.

**Correct verification query**:
```sql
SELECT pipeline, status, COUNT(*)
FROM people.pipelines
GROUP BY pipeline, status
ORDER BY COUNT(*) DESC;
```
Result: oliabo_zoom `suspect: 4.9M`, oliabo_chicago `suspect: 894K`, etc. All `suspect` = enrichment pipeline is dead.

### check_revenue_pipeline (WRONG)
```python
# Script does:
SELECT count(*) FROM velocity_events
WHERE timestamp > NOW() - INTERVAL '7 days'
```
**Problem**: `velocity_events` table does not exist.

**Correct**: Use `dealsdesk.deal_pipeline` directly:
```sql
SELECT stage, COUNT(*), MAX(updated_at)
FROM dealsdesk.deal_pipeline
GROUP BY stage;
```

### check_oliabo_pipeline (PARTIALLY WRONG)
```python
# Script queries:
SELECT pipeline_stage, count(*) FROM oliabo_pipelines
WHERE enrolled_by_user_id = 2
GROUP BY pipeline_stage
```
**Problem**: `lead_scraper.oliabo_leads` has no `enrolled_by` column. The `ecosystem_central.public.oliabo_pipelines` table exists but has zero rows — not a schema problem, actual zero enrollments.

---

## 2. enrichment-monolith Crashes Silently (Aug 31, 2026)

**Symptom**: `vera_enricher.vera_throughput = 0.0` for 5+ hours. `enrichment-monolith.service` appears healthy in systemd:
```
● enrichment-monolith.service - Enrichment Monolith
   Loaded: loaded, active (running) since Thu 2026-08-27 20:21:58 CDT; 3 days ago
   Main PID: 55829 (python)
```
But is actually crashing every cycle:
```
Traceback (most recent call last):
  File "/home/successbrian/scripts/enrichment_monolith.py", line 357, in run_cycle
    holehe_result = self.holehe_gen.run_cycle()
  File "/home/successbrian/scripts/enrichment_monolith.py", line 212, in run_cycle
    with get_pu_conn() as conn:
psycopg2.InterfaceError: connection already closed
```

**Root Cause**: The service process crashes → systemd restarts it → it crashes again within seconds → repeat. systemd shows `active (running)` because the service process is technically running between crashes. The 3-day uptime is the sum of all restart intervals, not a single continuous run.

**Detection**:
```bash
# Check for crash loop evidence
journalctl -u enrichment-monolith.service --since "1 hour ago" | grep -i "InterfaceError\|connection already closed"

# Check restart count
systemctl status enrichment-monolith.service
# Look for: "Main PID exited, code=exited, status=1/FAILURE"
# and "Scheduled restart job, restart counter is at N"

# enrichment-worker.service also crashes (restart counter at 10 on Aug 28)
systemctl status enrichment-worker.service
```

**Fix**: `sudo systemctl restart enrichment-monolith.service`

**Also affected**: `enrichment-worker.service` crashed Aug 28 with exit code 1 and has been restart-looping (restart counter at 10). A separate service from `enrichment-monolith`.

---

## 3. MSV Worker Restart — Correct Detection Sequence (confirmed Aug 31)

Always run these 3 checks in order before deciding to restart:

```bash
# 1. Worker CPU — are they actually stalled or just idle?
ps -eo pid,pcpu,etime,args --sort=-pcpu | grep -E 'msv_scraper|verified_msv_scraper' | head -20
# pcpu < 1% + etime > 30min = IDLE (not stalled)

# 2. Queue state — is there work to do?
PGPASSWORD=your-password-here psql -h 127.0.0.1 -U postgres -d people_unified -c "
  SELECT status, COUNT(*), MAX(created_at), MAX(claimed_at)
  FROM public.msv_queue GROUP BY status"
# pending COUNT > 0 but MAX(created_at) = months ago → stale queue, NOT worker issue

# 3. Feeder check — is people.people being fed to msv_queue?
PGPASSWORD=your-password-here psql -h 127.0.0.1 -U postgres -d people_unified -c "
  SELECT COUNT(*) FILTER (WHERE created_date > NOW() - INTERVAL '24 hours') as people_24h,
         (SELECT COUNT(*) FROM public.msv_queue
            WHERE status='pending' AND created_at > NOW() - INTERVAL '24 hours') as new_queue_24h
  FROM people.people"
# people_24h=64K but new_queue_24h=0 → FEEDER BROKEN (Aug 31: feeder dead since June 22)
```

**Decision tree**:
- Workers running, queue empty, CPU < 1% → FEEDER broken → do NOT restart workers
- Workers running, queue full, CPU < 1% → Workers crashed → kill + restart
- Workers running, queue full, CPU > 50% → Working, just slow → leave alone
- No workers running → Service stopped → restart service
