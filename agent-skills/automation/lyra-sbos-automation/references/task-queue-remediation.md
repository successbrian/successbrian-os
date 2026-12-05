# SBOS Task-Queue Remediation (at_risk stall pattern)

The stall: `successbrian_os.tasks` accumulates rows in `status='at_risk'` while
`pending`/`backlog` go to 0 — so every worker polls, finds nothing, and sits
idle. Up to 2,677 tasks sat untouched for 8–15 days before this was fixed.

## Status vocabulary (successbrian_os.tasks)

| status      | meaning                                      | who consumes it                              |
|-------------|----------------------------------------------|----------------------------------------------|
| `pending`   | ready to work (written by altair_intake.py)  | sbos_execution_worker, sbos_autonomous_executor |
| `backlog`   | ready to work (older vocabulary)             | sbos_worker, task_dispatcher                  |
| `in_progress` / `active` | claimed                            | (transient)                                   |
| `at_risk`   | past `target_date`, still open               | **NOBODY** — the gap                          |
| `stuck`     | `stale_flag='stuck'` (monitor flagged)       | needs reset-with-retry-cap                    |
| `completed` / `archived` / `cancelled` / `blocked` | terminal states          | —                                             |

There is NO mechanism that re-evaluates `at_risk` back into `pending`. That is
the exact gap Lyra's `task_queue_health.py` fills.

## goal_id resolution (two tables, no FK)

`goal_id` is a loose integer with no FK. It matches `public.goals` for most
rows and `successbrian_os.sbos_goals` for a few. Always:

```sql
LEFT JOIN successbrian_os.sbos_goals g1 ON g1.id = t.goal_id
LEFT JOIN public.goals g2              ON g2.id = t.goal_id
```

ACTIVE goal statuses: `active, planning, in_progress, blocked, on_hold`.

## Remediation buckets (dry-run first, then --apply)

For every `at_risk` task, classify into exactly one action:

1. **requeue** — goal exists AND active AND not stuck → `UPDATE ... SET status='pending', stale_flag=NULL, target_date=now()+7d`.
2. **cancel_orphan** — `goal_id IS NULL` OR matches nothing in EITHER table → `status='cancelled'` (dead work; root cause is a generator writing bogus goal_ids).
3. **cancel_resolved** — goal exists but status is completed/cancelled/archived → `status='cancelled'`.
4. **stuck_reset** — `stale_flag='stuck'` AND goal active → reset to `pending` with a retry cap (track retries in `altair.lyra_queue_remediation_log`; cap 3). Over cap → leave + escalate to Brian.
5. **stuck_dead** — stuck AND goal missing/resolved → fall through to cancel.

Per-run caps (avoid one huge transaction): requeue ≤ 500, cancel ≤ 2000,
stuck-reset ≤ 200. The daemon runs every 15 min so the rest drain on the next
tick.

## Log table

`altair.lyra_queue_remediation_log (task_id, action, detail, created_at)` —
every mutation is logged so cancellations are auditable/reversible.

## Invariants that catch bugs

- `sum(requeue, cancel_resolved, cancel_orphan, stuck_active, stuck_dead) == count(status='at_risk')`
- After apply: `at_risk` should be 0 (or only the stuck-over-cap remainder).

## Escalation

Lyra's daemon alerts Brian (via `alert_escalate.alert` → agent_dreams +
knowledge_bridge) when stuck-over-cap > 0 OR cancelled_orphan ≥ 100 in one run
(≥100 orphans is a signal the upstream generator is writing bad goal_ids —
investigate `assigned_by`, e.g. `sbos-crewai-1`).

## Files

- `/home/successbrian/.hermes/profiles/lyra/scripts/sbos/task_queue_health.py`
  (`--check`, dry-run default, `--apply`; psql-subprocess only, no psycopg2)
- wired into `health_check.py` (check) + `lyra_15min_health.py` (auto-fix on
  `task_queue*` issues)
