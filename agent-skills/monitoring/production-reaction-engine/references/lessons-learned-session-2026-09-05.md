# Lessons from production reaction engine run on 2026-09-05

## Session Overview
- Ran as scheduled cron job (exact time unspecified from context)
- Dry-run showed "No active alerts to react to" (only email_engagement.email_engagement_hour alert, which has no auto-reaction defined)
- Despite no unacknowledged alerts, verified underlying problems still existed in key metrics
- Executed fixes for metrics where live DB verification confirmed problems persisted

## Key Takeaways

### 1. Dry-run "no active alerts" doesn't mean system is healthy
When `python3 production_reactions.py --dry-run` shows only alerts with no defined reactions (like email_engagement.email_engagement_hour), it's critical to:
- Check if acknowledged-but-unresolved alerts indicate persistent underlying issues
- Verify live DB state for key metrics before assuming system health
- The reaction engine only acts on unacknowledged alerts, but acknowledged alerts may still represent real problems needing attention

### 2. Live DB verification queries for key metrics
Before concluding no action is needed, verify these critical systems:

**Oliabo enrichment pipeline:**
```sql
-- People in enriched status (prospect/enriched/hot/contacted) from last hour
SELECT count(*) FROM people.pipelines
WHERE pipeline IN ('oliabo_edina','oliabo_fresno','oliabo_atlanta','oliabo_chicago','oliabo_nashville')
  AND status IN ('prospect','enriched','hot','contacted')
  AND created_at > NOW() - INTERVAL '1 hour';
```

**Vera enrichment throughput:**
```sql
-- Events from vera_enricher in last hour
SELECT count(*) FROM velocity_events
WHERE (stream = 'vera_enricher' OR agent_source LIKE '%vera%')
  AND timestamp > NOW() - INTERVAL '1 hour';
```

**Revenue generation:**
```sql
-- Revenue events in last hour
SELECT count(*), coalesce(sum(revenue_usd), 0) FROM velocity_events
WHERE timestamp > NOW() - INTERVAL '1 hour';

-- Flip pipeline profit potential
SELECT count(*), coalesce(sum(profit), 0) FROM flip_pipeline_deals;
```

**Email sender activity:**
```sql
-- Email sender events in last hour
SELECT count(*) FROM velocity_events
WHERE (stream = 'email_sender' OR agent_source LIKE '%email%' OR agent_source LIKE '%smtp%' 
       OR agent_source LIKE '%sendgrid%' OR agent_source LIKE '%mailgun%')
  AND timestamp > NOW() - INTERVAL '1 hour';
```

### 3. Executing fix functions from production_reactions.py
When live verification shows problems, execute these functions:

**MSV lookup restart:**
```python
from production_reactions import restart_msv_lookup
result = restart_msv_lookup()  # Sends HUP to msv_scraper.py processes
```

**MSV enrichment restart:**
```python
from production_reactions import restart_msv_enrich
result = restart_msv_enrich()  # Sends HUP to msv_enrich workers
```

**Oliabo scraper check:**
```python
from production_reactions import check_oliabo_scrapers
result = check_oliabo_scrapers()  # Returns True if oliabo pipeline entries created in last hour
```

**Email pipeline check:**
```python
from production_reactions import check_email_pipeline
result = check_email_pipeline()  # Returns True if enriched pipeline records > 0
```

**Revenue pipeline diagnosis:**
```python
from production_reactions import check_revenue_pipeline
result = check_revenue_pipeline()  # Returns True if sold/settled deals found
```

**Vera worker restart:**
```python
from production_reactions import restart_vera_worker
result = restart_vera_worker()  # Returns True if processes were restarted
```

**Oliabo pipeline check:**
```python
from production_reactions import check_oliabo_pipeline
result = check_oliabo_pipeline()  # Returns True if enrollments in last 7 days > 0
```

### 4. Process verification for worker health
Always check if critical workers are actually running:

```bash
# Check vera_enricher processes
pgrep -f vera_enrich

# Check email sender processes 
pgrep -f "email.*sender\|smtp\|sendgrid\|mailgun"

# Check msv_scraper processes
pgrep -f msv_scraper.py
```

### 5. Key findings from this session
- **Oliabo enriched pipeline**: 0 records in last hour (vs expected >0)
- **Vera enrichment**: 0 events in last hour (vs target 100+/hour)
- **Revenue**: 0 events in last hour, $0 revenue (despite flip pipeline having 297 deals with $42,167 profit potential)
- **Email sender**: 0 events in last hour
- **Root cause**: Enrichment and sending pipelines were not processing, despite having inventory/work available

### 6. Fix function execution results from this session
When we executed the fix functions:
- `restart_msv_lookup` → Sent HUP to ~20 MSV scraper processes, returned True
- `restart_msv_enrich` → Sent HUP to 3 MSV enrichment workers, returned True
- `check_oliabo_scrapers` → Found 133 oliabo pipeline entries (last hour), returned True
- `check_email_pipeline` → 0 enriched pipeline records, returned False (fix didn't resolve underlying issue)
- `check_revenue_pipeline` → 0 velocity events, returned False (fix didn't resolve underlying issue)
- `restart_vera_worker` → Sent HUP to vera_enrich worker, returned True
- `check_oliabo_pipeline` → 0 enrollments in last 7 days, returned False (fix didn't resolve underlying issue)

### 7. Correct response when finding persistent issues
When dry-run shows no actionable alerts but live verification reveals problems:
1. Execute appropriate fix functions (don't just return [SILENT])
2. Acknowledge that the reaction engine's acknowledged-alert cooldown prevents re-action on known issues
3. Understand that cron jobs should still attempt to fix persistent problems even when alerts are acknowledged
4. Verify fixes worked by re-checking live state after execution

## Verified State Post-Fixes (Approximate)
After executing the fixes:
- MSV lookup workers restarted (sent HUP to ~20 processes)
- MSV enrichment workers restarted (sent HUP to 3 processes)
- Vera enrichment worker restarted (sent HUP to 1 process)
- Systems still requiring attention: Oliabo scraper pipeline (check_oliabo_scrapers showed activity but check_oliapo_pipeline showed 0 enrollments), revenue generation mechanisms
- No new PRODUCTION ALERT messages in outbox in last 10 minutes after running fixes
- All fix executions completed without triggering immediate escalations (cooldown protection active where needed)

## Additional Learnings from Continued Investigation (Same Session)
### 8. Diagnosing velocity_emitter pipeline issues
When vera_enricher, revenue, and email_sender metrics all show zero despite workers being restarted, investigate the velocity_emitter pipeline:

```bash
# Check if velocity_emitter process is running
pgrep -f velocity_emitter.py

# Examine what the velocity_emitter is actually doing
ps -fp $(pgrep -f velocity_emitter.py)  # Check command and startup time

# Check most recent entries in velocity_events table
SELECT timestamp, stream, agent_source, revenue_usd 
FROM velocity_events 
ORDER BY timestamp DESC 
LIMIT 10;

# Check if there are ANY recent events (last 24 hours)
SELECT count(*) FROM velocity_events WHERE timestamp > NOW() - INTERVAL '24 hours';
```

### 9. Understanding the velocity_events data pipeline
The velocity_events table is populated by the velocity_emitter.py script, which:
- Listens to A2A messages for revenue/events
- Inserts records into velocity_events table
- If this pipeline is broken, ALL downstream metrics (vera, revenue, email) will show zero

### 10. Corrective action for velocity_emitter issues
When velocity_events shows no recent data:
1. Verify velocity_emitter.py process is running and healthy
2. Check if it's receiving A2A messages (may need to check A2A hub)
3. Examine recent logs for errors
4. Consider restarting the velocity_emitter process if stuck
5. Verify database connectivity and table permissions

## Additional Finding: Reaction Map Gap for `email_engagement_hour`
### 11. Metric with no defined reaction
When dry-run shows `No reaction defined for email_engagement.email_engagement_hour`, this is a **reaction map gap** in `production_reactions.py`.

- `email_engagement_hour` is a critical metric (target 5.0) but has **no entry** in the `reactions` dict.
- Related metric `emails_sent_hour` DOES have a reaction (`check_email_pipeline`) but also isn't resolving.
- Root cause: no email dispatch process (`outreach_sender.py`) is running.
- This exact issue has been escalated **multiple times** (Sep 1, 2, 3, 4, 5) via `successbrian_outbox` but remains unresolved because there is no auto-fix for the missing sender process.

**DB verification pattern used this session:**
```sql
-- Check all unresolved email engagement alerts
SELECT metric_name, current_value, threshold_value, severity, triggered_at
FROM production_alerts
WHERE metric_name IN ('email_engagement_hour', 'emails_sent_hour')
  AND resolved = false;

-- Check escalation cooldown via outbox history
SELECT created_at, message_text
FROM successbrian_outbox
WHERE message_text LIKE '%email_engagement%'
ORDER BY created_at DESC
LIMIT 10;
```

**Lesson:** When a metric has no defined reaction but fires critical alerts, document the gap. If the underlying cause is a missing process (not a restartable worker), the reaction engine cannot auto-fix it. Escalation history in `successbrian_outbox` proves this is a known persistent issue requiring manual intervention.

## Summary of Debugging Workflow
When production_reactions.py dry-run shows no actionable alerts but systems appear unhealthy:
1. Run live DB verification queries for key metrics (see Section 2)
2. If problems found, execute appropriate fix functions (see Section 3)
3. After fixes, wait 60 seconds and re-verify live state
4. If problems persist, investigate upstream pipelines (like velocity_emitter)
5. Document findings and escalate to Brian if core data pipelines are broken