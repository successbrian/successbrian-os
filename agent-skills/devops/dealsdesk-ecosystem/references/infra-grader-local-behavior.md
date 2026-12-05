# Local Infra Grader Behavior - Interpreting "Graded 0 Items"

## Overview
When running the local infra grader (`grade_infra_local.py`), seeing "Graded 0 items" is normal and expected in most cases. This does not indicate a problem or that there are no items to grade.

## Common Causes

### 1. Lost Race to 24/7 Agent (Most Common)
The DealsDesk 24/7 agent (`dealsdesk-agent.service`) processes infra_sourcing items from the grading queue before the local grader can reach them.

**Verification:**
- Check agent status: `ps aux | grep dealsdesk_agent | grep -v grep`
- Look for "lost_race" in system_operations_log

### 2. Queue Empty Temporarily
The grading queue may be empty between runs of the `infra_sourcing_engine.py`.

### 3. All Items Already Processed
Items may have been graded, skipped, or completed in previous runs.

## Expected Output Interpretation

| Output Pattern | Meaning | Action Required |
|----------------|---------|-----------------|
| `"Graded 0 items"` + `"reason": "lost_race"` | Healthy system, 24/7 agent is working | None - normal operation |
| `"Graded X items"` (X > 0) | Local grader processed items before 24/7 agent | Monitor for consistency |
| Consistent `"Graded 0 items"` | Normal when 24/7 agent is active and catching items first | Verify 24/7 agent is running |
| `"Graded 0 items"` + errors in log | Actual problem needing investigation | Check SearXNG, DB connectivity |

## Verification Commands

```bash
# Check if DealsDesk 24/7 agent is active
ps aux | grep dealsdesk_agent | grep -v grep

# Review recent grading activity
psql -h 127.0.0.1 -U postgres -d ecosystem_central -c "
SELECT status, COUNT(*) 
FROM grading_queue 
WHERE status IN ('graded', 'skipped', 'done') 
GROUP BY status;
"

# Check system_operations_log for grader activity
psql -h 127.0.0.1 -U postgres -d ecosystem_central -c "
SELECT timestamp, action_type, status, payload->>'reason' as reason
FROM system_operations_log 
WHERE action_type LIKE '%grade_infra%' 
ORDER BY timestamp DESC 
LIMIT 5;
"

# Check pending items in grading queue
psql -h 127.0.0.1 -U postgres -d ecosystem_central -c "
SELECT COUNT(*) as pending_count
FROM grading_queue gq
JOIN marketplace_listings ml ON gq.listing_id = ml.id
WHERE gq.status = 'pending' 
  AND ml.scraped_via IN ('infra_sourcing', 'manual_infra_sourcing');
"
```

## References in System Logs
Typical log entries showing normal operation:
```
2026-08-28 00:26:06.773687-05 | infra_grader_cron | grade_infra_local | success | 
{"reason": "lost_race", "details": "grading_queue has 0 pending infra items; all 526 infra_sourcing items already graded by 24/7 agent (dealsdesk-agent.service PID 3157 active). 7 new items ingested in last 24h (all at 06:00), already consumed.", ...}

2026-08-25 18:27:31.413966-05 | infra_grader_cron | grade_infra_local | success | 
{"reason": "lost_race_to_24h_agent", "queue_total": 32131, "graded_items": 0, "agent_running": true, ...}
```

## Key Takeaway
Seeing "Graded 0 items" from the local infra grader is typically a sign of a HEALTHY system where the 24/7 DealsDesk agent is actively doing its job and processing items before the local grader can reach them. This is the expected normal state of operations.