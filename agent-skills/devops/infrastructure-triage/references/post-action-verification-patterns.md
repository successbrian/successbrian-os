# Post-Action Verification Patterns

Use these patterns when verifying that a corrective action (worker restart, pipeline fix, etc.) actually resolved the underlying issue.

## Principle: Trust but Verify
Never assume an action worked based on execution alone. Always validate with live system checks.

## Verifying Worker Restarts

After sending a signal to restart a worker (e.g., `kill -HUP <pid>` or systemd restart):

### 1. Confirm Process Persistence
```bash
# Should return PID(s) - verifies process wasn't killed accidentally
pgrep -f <worker_name>
```

### 2. Check for Fresh Work Completion
Verify the worker is actively processing by checking recent completions in source tables:

```sql
-- For vera_enrich worker
SELECT count(*) FROM people.people 
WHERE vera_date IS NOT NULL 
AND people.created_date > NOW() - INTERVAL '10 minutes';

-- For email enrichment workers  
SELECT count(*) FROM people.people 
WHERE enriched_at IS NOT NULL 
AND people.created_date > NOW() - INTERVAL '10 minutes';

-- For MSV lookup workers
SELECT count(*) FROM people.people 
WHERE msv_date IS NOT NULL 
AND people.created_date > NOW() - INTERVAL '10 minutes';
```

### 3. Validate Against Zero False Positives
- **count > 0**: Worker is actively processing (fix likely working)
- **count = 0 after 10-15 minutes**: Investigate further (worker may be stuck, misconfigured, or lacking input)

## Verifying Pipeline Fixes

After fixing a pipeline blockage (e.g., restarting a scraper, fixing credentials):

### 1. Check for New Entries
```sql
-- Oliabo pipeline entries in last hour
SELECT count(*) FROM people.pipelines 
WHERE pipeline LIKE 'oliabo_%' 
AND people.created_date > NOW() - INTERVAL '1 hour';
```

### 2. Verify Stage Progression
Ensure items are moving through the pipeline, not just being created:

```sql
-- Check for enriched/hot/contacted status (indicates processing)
SELECT count(*) FROM people.pipelines 
WHERE pipeline LIKE 'oliabo_%' 
AND status IN ('prospect','enriched','hot','contacted');
```

## Verifying Revenue Pipeline Fixes

After addressing a revenue zero alert:

### 1. Check Deal Pipeline for Graded Inventory
```sql
SELECT status, count(*) FROM deal_pipeline GROUP BY status;
```
- Look for GRADED deals (prerequisite for revenue generation)

### 2. Verify Flip Pipeline Profit Potential
```sql
SELECT count(*), coalesce(sum(profit), 0) FROM flip_pipeline_deals;
```
- Confirms inventory exists that could generate revenue

### 3. Confirm Velocity Events Recording (if applicable)
```sql
SELECT count(*), coalesce(sum(revenue_usd), 0) 
FROM velocity_events 
WHERE timestamp > NOW() - INTERVAL '1 hour';
```
- Validates revenue events are being tracked

## Critical Reminder
An action that doesn't move the metric is not a fix — it's just activity. Always verify with live system checks before considering an issue resolved.