# Lyra Daily Automation Loop Design
**Created:** September 14, 2026
**Purpose:** Document the self-improving daily automation loop

## Overview
The daily automation loop (`automation_loop.py`) runs at 7:00 AM via systemd timer and performs pattern analysis on the previous 24 hours of health check data. It proposes new fix-registry entries, creates kanban tasks for human review, recommends threshold adjustments, and executes active auto-fixes.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    DAILY AUTOMATION LOOP                     │
│  Runs: 7:00 AM via lyra-automation-loop.timer               │
└─────────────────────────────────────────────────────────────┘
                              │
              ┌───────────────┼───────────────┐
              ▼               ▼               ▼
    ┌─────────────────┐ ┌─────────────┐ ┌──────────────┐
    │  ANALYZE        │ │  PROPOSE    │ │  CREATE      │
    │  24h patterns   │ │  new fixes  │ │  kanban      │
    │  from health    │ │  for recur- │ │  tasks for   │
    │  check logs     │ │  ring issues│ │  human review│
    └─────────────────┘ └─────────────┘ └──────────────┘
              │               │               │
              ▼               ▼               ▼
    ┌─────────────────────────────────────────────────────────┐
    │              EXECUTE + LOG + ESCALATE                    │
    │  • Run auto-fixes for current issues                    │
    │  • Log to automation_loop.log                           │
    │  • Escalate critical failures via sbos_alert            │
    └─────────────────────────────────────────────────────────┘
```

## Pattern Analysis

### Input: 24h Health Check History
- 96 health checks per day (every 15 min)
- Each check returns: health status, issues list, metrics
- Patterns extracted: recurring issues, frequency, last seen

### Recurring Issue Thresholds
- `count >= 3`: Propose new auto-fix in fix_registry
- `count >= 5` and not service_down: Create kanban task for human review
- `count >= 10` for high_load: Recommend threshold adjustment

### Known Patterns (as of Sep 14 2026)
| Pattern | Typical Count/24h | Auto-Fix Proposed |
|---------|-------------------|-------------------|
| high_load | 12 | auto_high_load_v2 |
| service_down:holehe-turbo | 8 | auto_restart_holehe-turbo |
| service_down:pg-outbox-bridge | 3 | auto_restart_pg-outbox-bridge |
| n8n_down | 2 | auto_n8n_restart |
| disk_pct > 85 | 5 | auto_disk_cleanup |

## Fix Proposal Generation

For each pattern with `count >= 3`:
1. Generate fix_id: `auto_{pattern_name}`
2. Create command based on pattern type
3. Mark as `auto: true` for executor to run automatically
4. Insert into fix_registry table

### Example Fix Templates

**High Load:**
```python
{
    "id": "auto_high_load_v2",
    "name": "Auto High Load Mitigation v2",
    "condition": "load_1min > 25",
    "command": "systemctl restart holehe-turbo && systemctl restart msv-enrich && sleep 5 && pkill -f 'ollama serve' 2>/dev/null; true",
    "description": "Kill heavy ollama processes, restart enrichment workers",
    "auto": True
}
```

**Service Down:**
```python
{
    "id": f"auto_restart_{svc}",
    "name": f"Auto Restart {svc}",
    "condition": f"service_down:{svc}",
    "command": f"systemctl restart {svc}",
    "description": f"Auto-restart {svc} when down",
    "auto": True
}
```

## Kanban Task Creation

For patterns with `count >= 5` that aren't simple service restarts:
- Title: "Investigate recurring: {pattern} ({count}x in 24h)"
- Assignee: "altair" (for analysis)
- Priority: "high"
- Description includes pattern, count, last seen, recommended action

## Threshold Adjustment Recommendations

Based on observed patterns:
- If `high_load` count > 10/day: Recommend raising threshold from 20 to 25
- If `disk_pct > 85` count > 3/day: Recommend raising from 90 to 95
- Log recommendations for Brian's review

## Auto-Fix Execution

For current health check issues:
- `service_down:{svc}` → `systemd_control("restart", svc)`
- `high_load` → `execute_fix("auto_high_load_v2")`
- `n8n_down` → `systemd_control("restart", "n8n")`
- Log all results, escalate failures

## Logging

All activity logged to:
```
/home/successbrian/.hermes/profiles/lyra/state/automation_loop.log
```

Format:
```
2026-09-14T07:00:00.123456 | === DAILY AUTOMATION LOOP START ===
2026-09-14T07:00:00.123456 | Current health: degraded | Issues: ['high_load', 'service_down:holehe-turbo']
2026-09-14T07:00:00.123456 | Analyzed 5 patterns from last 24h
2026-09-14T07:00:00.123456 | PROPOSED FIX: auto_high_load_v2 - Auto High Load Mitigation v2
2026-09-14T07:00:00.123456 | KANBAN TASK: Investigate recurring: high_load (12x in 24h)
2026-09-14T07:00:00.123456 | THRESHOLD RECOMMENDATION: Consider raising load threshold from 20 to 25
2026-09-14T07:00:00.123456 | AUTO-FIX: Restarted holehe-turbo -> 0
2026-09-14T07:00:00.123456 | AUTO-FIX: High load mitigation -> success
2026-09-14T07:00:00.123456 | SUMMARY: {"health": "degraded", "patterns_analyzed": 5, "fixes_proposed": 2, "tasks_created": 1, "threshold_recommendations": 1, "auto_fixes_executed": 2}
2026-09-14T07:00:00.123456 | === DAILY AUTOMATION LOOP END ===
```

## Self-Improving Property

Each day:
1. New patterns detected from health checks
2. New auto-fix proposals generated
3. Fix-registry grows with tested mitigations
4. Next day: fewer manual interventions needed
5. System automates more each day

## Systemd Integration

Service: `lyra-automation-loop.service` (Type=oneshot)
Timer: `lyra-automation-loop.timer` (OnCalendar=*-*-* 07:00:00)

Deploy: `sudo bash /home/successbrian/deploy_lyra_sbos.sh`