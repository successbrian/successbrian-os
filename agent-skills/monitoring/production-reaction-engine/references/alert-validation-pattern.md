# Alert Validation Pattern — Verify Before Reacting

## Overview
Before executing any fix function from the production reaction engine, validate whether an alert represents a real issue or a false positive/metric bug. This prevents unnecessary worker restarts and focuses attention on genuine problems.

## Validation Steps

### 1. Check Underlying Data Sources Directly
Query the actual tables that the metric should reflect, not trusting the alert value at face value.

**Examples:**
- For `oliabo_leads.leads_with_email_hour`: Query `people_unified.people` for oliabo-tagged leads with `primary_email IS NOT NULL`
- For `vera_enricher.vera_throughput`: Query `people_unified.people.tasks` for `task_type='vera_enrich'` and `status='completed'`  
- For `msv_pipeline.msv_lookup_throughput`: Query `people_unified.people.tasks` for `task_type='msv_enrich'` completions

### 2. Use Validation Functions from production_reactions.py
Run the check_* functions which implement ground-truth validation logic:
- `check_email_pipeline()` — validates oliabo email pipeline health
- `check_oliabo_scrapers()` — validates oliabo scraper activity  
- `check_revenue_pipeline()` — validates revenue/deal pipeline flow
- `check_oliabo_pipeline()` — validates oliabo enrollment funnel

### 3. Examine Task Completion Rates
Check `people_unified.people.tasks` for recent completions of the relevant task type:
```sql
-- Vera enrichment completions (last hour)
SELECT COUNT(*) FROM people.tasks 
WHERE task_type = 'vera_enrich' 
  AND status = 'completed'
  AND completed_at > NOW() - INTERVAL '1 hour';

-- MSV enrichment completions (last hour) 
SELECT COUNT(*) FROM people.tasks 
WHERE task_type = 'msv_enrich' 
  AND status = 'completed'
  AND completed_at > NOW() - INTERVAL '1 hour';
```
Zero completions with healthy workers indicates queue starvation, not worker failure.

### 4. Check Queue Depths
Examine relevant queues to see if work is waiting to be processed:
```sql
-- Vera queue depth
SELECT COUNT(*) FROM people_unified.people.tasks 
WHERE task_type = 'vera_enrich' AND status = 'pending';

-- MSV lookup queue (via enrichment backlog proxy)
SELECT COUNT(*) FROM pipeline.searxng_query_queue 
WHERE status = 'pending';
```

### 5. Verify Process Health AND Work Availability
A healthy process with zero throughput may indicate:
- Queue starvation (no work to do) — do NOT restart
- External throttling (Cloudflare/API limits) — do NOT restart  
- Broken metric (querying wrong table) — investigate metric population

Only restart workers if: process is missing AND pending work exists in queue.

### 6. Check Multiple Time Windows
Distinguish temporary dips from sustained issues by checking multiple windows:
- Last 1 hour (alert trigger window)
- Last 6 hours (trend validation)
- Last 24 hours (broader context)

### 7. Validate Metric Collection
Confirm the metric population script is querying correctly:
- Right tables/columns
- Proper time windows (`created_at` vs `created_date` vs `updated_at`)
- Correct source (legacy vs active tables)

## Specific Validation Techniques (Sep 2 2026)

### Vera Throughput Alert (0.0 → target 100.0)
- **Check**: `people_unified.people.tasks` for `vera_enrich` task creation
-task creation in last 24h
- **Reality**: 0 tasks created → queue starvation, not worker failure
- **Action**: Do NOT restart vera_enricher; investigate upstream task generation

### Oliabo Leads With Email Alert (0.0 → target 40.0)  
- **Check**: `check_email_pipeline()` function logic
- **Reality**: 3,059,679 enriched pipeline records + 1 lead with email in last hour
- **Action**: No action needed; alert is false positive due to metric looking at wrong statuses

### General Validation Checklist
1. Query actual production tables directly (e.g., `lead_scraper.oliabo_leads`, `people.people`, `people.tasks`)
2. Compare against metric value in `production_hourly` 
3. Run relevant validation functions from `production_reactions.py` when available
4. If discrepancy > 2x, mark metric as suspect and investigate population script
5. Always verify process existence AND work queue depth before restarting workers

## When to Escalate vs When to Investigate
- **Escalate immediately**: Validation confirms real issue AND auto-fix functions exist AND have been tried
- **Investigate first**: Validation suggests false positive OR no clear auto-fix path exists
- **Never auto-restart**: Based solely on low throughput with healthy processes present