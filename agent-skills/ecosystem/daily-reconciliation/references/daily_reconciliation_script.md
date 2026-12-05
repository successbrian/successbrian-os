# Daily Reconciliation Script Reference

**Script**: `/home/agents/workspace/scripts/daily_reconciliation.py`

## Overview
Daily reconciliation system for $1,600/mo compute budget. Runs at 00:30 CT via cron.

## Core Functions

### 1. Budget Rollover (CRITICAL)
**Correct Logic**: Next month's `carried_forward_usd` = Current month's `total_available_usd - spent_usd`
```sql
UPDATE ecosystem.monthly_budget next_mb
SET carried_forward_usd = GREATEST(0, curr_mb.total_available_usd - curr_mb.spent_usd)
FROM ecosystem.monthly_budget curr_mb
WHERE next_mb.budget_month = 'next_month'::date
  AND curr_mb.budget_month = 'current_month'::date;
```

**Bug Fixed**: Originally used next month's own `total_available_usd` (circular reference). Fixed by JOINing to current month.

### 2. Overdue Detection
- Projects past `target_completion_date` → A2A alert to `meghan-alpha`
- Tasks past `due_date` → A2A alert to `meghan-alpha`
- Creates `agent_activity` records for audit trail

### 3. Budget Variance Alerts
- >90% spent → warning alert
- >100% spent → over-budget alert
- Both sent via A2A to `meghan-alpha`

### 4. Daily Budget Summary
A2A report to `meghan-alpha` with:
- All months: allocated + carried = total | spent | remaining | % used
- Current month status highlighted

### 5. Auto-Block Projects
Projects >7 days overdue → status='blocked'

## Cron Setup
```bash
30 0 * * * /home/agents/workspace/scripts/daily_reconciliation.py >> /home/agents/workspace/logs/daily_reconciliation.log 2>&1
```

## Permissions Required
```sql
GRANT USAGE ON SCHEMA ecosystem TO successbrian;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA ecosystem TO successbrian;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA ecosystem TO successbrian;
ALTER DEFAULT PRIVILEGES IN SCHEMA ecosystem GRANT ALL ON TABLES TO successbrian;
ALTER DEFAULT PRIVILEGES IN SCHEMA ecosystem GRANT ALL ON SEQUENCES TO successbrian;
```

## Key Tables (ecosystem schema)
- `monthly_budget` — 8 months pre-seeded, carry-forward computed daily
- `projects` — Compute projects with target_completion_date
- `tasks` — Purchase tasks linked to projects
- `agent_activity` — Alerts recorded for audit trail

## Common Pitfalls
1. **Circular rollover** — Using next month's own `total_available_usd` instead of current month's remaining
2. **Missing GRANT** — Script fails with "permission denied for schema ecosystem"
3. **Month boundary** — Rollover only changes on month boundary; daily runs are idempotent
4. **A2A delivery** — Alerts go to `meghan-alpha` and `altair` via knowledge_bridge

## Verification
Run: `python3 /home/agents/workspace/scripts/daily_reconciliation.py`
Expected output includes:
- "RECONCILIATION COMPLETE"
- Budget summary showing Sept = $3,200 (Aug $1,600 carried)
- All budgets healthy