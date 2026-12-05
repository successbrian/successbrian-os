# Harness Stagnation Check

SQL to compare consecutive harness runs and detect when the system is stuck.

## Get Last Two Runs from HARNESS_STATUS.md

```bash
# Extract key metrics from last two harness entries
grep -E "SBOS health|Gates:|Planning projects|Stalled|Actions taken" \
  /home/agents/workspace/plans/HARNESS_STATUS.md | tail -10
```

## Check if Stale Critical Task Count Changed

```sql
-- Current count
SELECT COUNT(*) AS stale_critical
FROM tasks
WHERE priority = 'critical'
  AND status IN ('pending', 'in_progress')
  AND created_at < NOW() - INTERVAL '48 hours';

-- Compare with a known past snapshot (e.g., 24h ago)
SELECT COUNT(*) AS stale_critical_24h_ago
FROM tasks
WHERE priority = 'critical'
  AND status IN ('pending', 'in_progress')
  AND created_at < NOW() - INTERVAL '48 hours'
  AND created_at < NOW() - INTERVAL '24 hours';
```

## Detect Gate Progress

```sql
-- Gates that PASSED in last 24h (new passages = progress)
SELECT gate_key, gate_name, status, current_value, threshold
FROM money_flow_gates
WHERE updated_at > NOW() - INTERVAL '24 hours'
  AND status = 'passed';
```

## Decision Rule

If ALL of these are true -> STAGNATION (escalate to Brian):
- Stale critical task count unchanged across 2+ runs
- Same number of gates passing (same gate_keys)
- Planning project count unchanged
- Actions taken = 0 in latest run

## Escalation Format for Brian

Present top 5 oldest stale critical tasks, each with:
1. Task ID and title
2. Days stalled
3. Specific blocker (what decision/action Brian needs to take)
4. Estimated impact of resolving it