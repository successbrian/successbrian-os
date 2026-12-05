# Production Alert Verification Procedures
## Verification procedures for production alerts before executing fixes

### Verification Workflow
1. Run `production_reactions.py --dry-run` to see candidate reactions
2. For each alert, verify against live DB using specific queries below
3. Execute fix only if verification confirms genuine, ongoing issue
4. Check escalation cooldown before considering Brian notification

### Alert-Specific Verification Procedures

#### vera_enricher.vera_throughput (target 100/hr)
- Check process: `pgrep -af vera_enrich` (should show active vera_enricher.py)
- Check DeepSeek balance: `scripts/check-deepseek-balance.sh` (negative balance halts enrichment)
- Check recent activity: 
  ```sql
  SELECT count(*) FROM vera_enricher_task 
  WHERE completed_at > NOW() - INTERVAL '2 hours'
  ```
- Check people enrichment: 
  ```sql
  SELECT count(*) FROM people.people 
  WHERE vera_date > NOW() - INTERVAL '2 hours'
  ```

#### revenue.revenue_hour (target ~6.85/hr)
- Check velocity events: 
  ```sql
  SELECT count(*), coalesce(sum(revenue_usd),0) 
  FROM velocity_events 
  WHERE timestamp > NOW() - INTERVAL '1 hour'
  ```
- Check deal pipeline: 
  ```sql
  SELECT status, count(*) 
  FROM deal_pipeline 
  GROUP BY status
  ```
- Check flip pipeline: 
  ```sql
  SELECT count(*), coalesce(sum(profit),0) 
  FROM flip_pipeline_deals
  ```

#### oliabo_leads.leads_with_email_hour (target 40/hr)
- Check oliabo pipeline entries: 
  ```sql
  SELECT count(*) 
  FROM people.pipelines 
  WHERE pipeline LIKE 'oliabo_%' 
    AND created_at > NOW() - INTERVAL '1 hour'
  ```
- Check people with email: 
  ```sql
  SELECT count(*) 
  FROM people.people 
  WHERE primary_email IS NOT NULL 
    AND primary_email != '' 
    AND msv_date IS NOT NULL
  ```
- Check recent oliabo status (should include active statuses):
  ```sql
  SELECT pipeline, status, created_at
  FROM people.pipelines
  WHERE pipeline LIKE 'oliabo_%'
    AND created_at > NOW() - INTERVAL '24 hours'
  ORDER BY created_at DESC
  LIMIT 10
  ```

#### email_engagement.email_engagement_hour (target 5/hr)
- Check email engagement events: 
  ```sql
  SELECT count(*) 
  FROM velocity_events 
  WHERE event_type IN ('email_open','email_click') 
    AND timestamp > NOW() - INTERVAL '1 hour'
  ```
- Alternative: check email tracking tables if available

### Escalation Cooldown Logic
Before triggering Brian escalation, verify no recent alert for same pipeline.metric:
```sql
SELECT count(*) 
FROM successbrian_outbox 
WHERE agent='altair' 
  AND message_text LIKE '%{pipeline}%{metric}%' 
  AND message_text LIKE '%PRODUCTION ALERT%{pipeline}.{metric}%' 
  AND created_at > NOW() - INTERVAL '6 hours'
```
If count > 0, escalation is suppressed (within cooldown window).

### Common Root Causes Observed
- **DeepSeek negative balance/DEPROVISIONED**: halts all enrichment processes (verified via check-deepseek-balance.sh)
- **Two-layer cron bug**: 
  - Layer 1: scheduler appears healthy but valid keys missing (last_run_at stale since Jun 15 pattern)
  - Layer 2: followup job queries wrong table (lead_scraper.email_events instead of people.email_tracking)