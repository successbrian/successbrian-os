---
name: daily-reconciliation
description: "Run daily $1,600 compute budget reconciliation."
author: Altair
version: 1.0.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Daily Reconciliation System

Manages the $1,600/mo compute budget with daily automated reconciliation. Runs at 00:30 CT via cron.

## Trigger
- Daily cron at 00:30 CT (`30 0 * * *`)
- Manual invocation for testing
- After any spend transaction recorded

## Core Responsibilities
1. **Budget Rollover** — Current month's remaining → next month's carry-forward
2. **Overdue Detection** — Projects/tasks past due → A2A alerts to Meghan/meghan-alpha
3. **Budget Variance** — 90%/over-budget alerts → A2A alerts
4. **Daily Summary** — Budget snapshot → A2A report to Meghan
5. **Auto-Block** — Projects >7 days overdue → status='blocked'
5. **Snapshot** — Daily budget state logged for trend tracking

## Key Tables (ecosystem schema)
- `monthly_budget` — 8 months pre-seeded, carry-forward computed daily
- `projects` — Compute projects with target_completion_date
- `tasks` — Purchase tasks linked to projects
- `agent_activity` — Alerts recorded for audit trail

## Budget Rollover Logic (CRITICAL)
**Correct**: Next month's `carried_forward_usd` = Current month's `total_available_usd - spent_usd`
**Wrong**: Using next month's own row (circular reference)

```sql
UPDATE ecosystem.monthly_budget next_mb
SET carried_forward_usd = GREATEST(0, curr_mb.total_available_usd - curr_mb.spent_usd)
FROM ecosystem.monthly_budget curr_mb
WHERE next_mb.budget_month = 'next_month'::date
  AND curr_mb.budget_month = 'current_month'::date;
```

## Cron Setup
```bash
30 0 * * * /home/agents/workspace/scripts/daily_reconciliation.py >> /home/agents/workspace/logs/daily_reconciliation.log 2>&1
```

## Script Location
`/home/agents/workspace/scripts/daily_reconciliation.py`

## Verification
Run: `python3 /home/agents/workspace/scripts/daily_reconciliation.py`
Expected: "RECONCILIATION COMPLETE" with budget summary showing Sept = $3,200 (Aug $1,600 carried)

## Permissions Required
```sql
GRANT USAGE ON SCHEMA ecosystem TO successbrian;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA ecosystem TO successbrian;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA ecosystem TO successbrian;
```

## Common Pitfalls
1. **Circular rollover** — Using next month's own `total_available_usd` instead of current month's remaining
2. **Missing GRANT** — Script fails with "permission denied for schema ecosystem"
4. **Month boundary** — Rollover only changes on month boundary; daily runs are idempotent
5. **A2A delivery** — Alerts go to `meghan-alpha` and `altair` via knowledge_bridge

## Related Skills
- `ecosystem-schema-migration` — Schema that holds the budget tables
- `anythingllm-ecosystem-integration` — Self-learning can consume reconciliation data
- `ecosystem-orchestration` — Higher-level orchestration that may consume reconciliation alerts