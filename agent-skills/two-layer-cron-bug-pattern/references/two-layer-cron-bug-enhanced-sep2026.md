# Two-Layer Cron Bug Pattern — Enhanced Sep 2026

## Pattern Overview
A cron job appears "healthy" (gateway up, keys valid) but produces no output. Root cause is almost always a **two-layer failure**:

### Layer 1: Scheduler Dead Despite Healthy Gateway
- `last_run_at` is stale (weeks/months old)
- Gateway process running and healthy
- API keys valid
- But the cron scheduler itself is not firing

### Layer 2: Followup Job Queries Wrong Table
- Even if Layer 1 fires, the actual work script queries a non-existent or wrong table
- Example: `lead_scraper.email_events` instead of `people.email_tracking`
- Or `prospecting` skill used where `enrichment-pipeline` required

## Real-World Examples (Confirmed Sep 4-5, 2026)

| Agent/Job | Layer 1 Symptom | Layer 2 Symptom |
|-----------|------------------|------------------|
| **Oliabo-lead** | `last_run_at` stale since Jun 15 | Queries wrong table |
| **Vera-enrich-cycle-001** | Healthy gateway | Used 'prospecting' (category misused as skill) instead of enrichment-pipeline |
| **Dead-MLM** | `last_run_at` stale since Jun 15 | Healthy gateway + valid keys |
| **DeepSeek enrichment** | `last_status: ok`, recent `last_run_at` | Zero output due to negative balance (credential failure) |

## Enhanced Detection Procedure

**ANY agent with "healthy but silent" cron MUST check BOTH layers:**

### Layer 1: Scheduler Health
```sql
-- Check cron job last_run_at recency
SELECT job_id, name, last_run_at, status 
FROM cron.job_run_details 
WHERE job_id = '<job_id>' 
ORDER BY start_time DESC LIMIT 1;

-- Check gateway health
ps aux | grep hermes | grep gateway

-- Check API keys present
grep -r "DEEPSEEK_API_KEY\|OPENAI_API_KEY" ~/.hermes/profiles/*/config.yaml
```

### Layer 2: Job Execution
```sql
-- Verify script path exists
ls -la ~/.hermes/profiles/altair/scripts/<script_name>.py

-- Verify table names in SQL
grep -r "FROM.*\." ~/.hermes/profiles/altair/scripts/<script_name>.py

-- Check DeepSeek balance
scripts/check-deepseek-balance.sh

-- Check for auth errors in logs
journalctl -u <service> --since "1 hour ago" | grep -i "auth\|401\|403\|unauthorized"
```

## Quick Diagnostic Script

```bash
#!/bin/bash
# two-layer-cron-check.sh
JOB_ID=$1

echo "=== Layer 1: Scheduler ==="
psql -c "SELECT job_id, last_run_at, status FROM cron.job_run_details WHERE job_id='$JOB_ID' ORDER BY start_time DESC LIMIT 1"

echo "=== Layer 2: Job Config ==="
psql -c "SELECT script, schedule FROM cron.job WHERE job_id='$JOB_ID'"

echo "=== Layer 2: Table Verification ==="
SCRIPT=$(psql -t -c "SELECT script FROM cron.job WHERE job_id='$JOB_ID'")
if [ -f "$SCRIPT" ]; then
    echo "Script exists: $SCRIPT"
    grep -E "FROM\s+\w+\.\w+" "$SCRIPT" | head -20
else
    echo "SCRIPT NOT FOUND: $SCRIPT"
fi

echo "=== Layer 2: Credentials ==="
scripts/check-deepseek-balance.sh 2>/dev/null || echo "Balance check failed"
```

## Systemic Prevention
1. **Cron job creation checklist**: 
   - [ ] Script file exists and is executable
   - [ ] All table names verified against live schema
   - [ ] API keys tested before deploy
   - [ ] `last_run_at` monitoring alert configured

2. **Automated fleet check** (run daily):
   ```sql
   SELECT job_id, name, last_run_at, NOW() - last_run_at AS stale_since
   FROM cron.job
   WHERE last_run_at < NOW() - INTERVAL '6 hours'
     AND schedule IS NOT NULL
   ORDER BY stale_since DESC;
   ```

3. **Reference**: `two-layer-cron-bug-pattern` skill contains full diagnostic workflow