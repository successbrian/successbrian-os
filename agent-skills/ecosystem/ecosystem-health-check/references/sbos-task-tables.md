# SBOS Task Tables & TUI Dashboard Status Bar (Sep 28 2026)

SBOS task data lives in **`ecosystem_central`** — NOT in the `altair` DB (`altair` has no task tables). Several task tables exist; only ONE is live.

## Tables

| Table | Status |
|-------|--------|
| `successbrian_os.tasks` | **LIVE** — task-dispatcher + workers poll this |
| `public.sbostasks` | legacy — has data but no reader (invisible to workers) |
| `public.tasks` | legacy/dead |
| `dealsdesk.tasks`, `pipeline.tasks`, `people.org_tasks`, `public.gamma_tasks`, `public.ai_task_queue`, `public.canonical_tasks`, `public.penny_task_queue`, `public.huddle_tasks`, `public.deliberation_tasks` | domain-specific |

Full list: `SELECT schemaname, tablename FROM pg_tables WHERE tablename ILIKE '%task%' OR tablename ILIKE '%sbos%'` on `ecosystem_central`.

## TUI Dashboard Status Bar Mapping

The header line (`⚡ N/N agents · open · done · stuck · models · $net · alerts`) maps directly to `successbrian_os.tasks`:

- **done** = `COUNT(*) WHERE status='completed'`
- **open** = `status IN ('at_risk','in_progress','active','blocked')` — at_risk is the bulk (2677 of 2682 in Sep 2026)
- **stuck** = `status='at_risk' AND stale_flag='stuck'`

## Verify

```bash
psql -h /var/run/postgresql -U successbrian -d ecosystem_central \
  -c "SELECT status, stale_flag, count(*) FROM successbrian_os.tasks GROUP BY 1,2 ORDER BY 3 DESC;"
```

Note: `successbrian_os.tasks` has a `stale_flag` column carrying `'stuck'` for tasks flagged stale; `status='at_risk'` is the open backlog state, and `completed` is the done state.

## Worker Idle Diagnostic (Sep 28 2026)

Workers poll `status='pending'` ONLY. When workers are alive but logging "no pending tasks" while the dashboard shows thousands "open", the backlog is NOT pending — it's `at_risk`/`in_progress`/`active`/`blocked`.

Signal chain:
1. `SELECT count(*) FROM successbrian_os.tasks WHERE status='pending';` → **0** = workers are correctly idle, nothing to pick up.
2. `journalctl -u sbos-worker.service -n 5` → "Cycle NNNN: no pending tasks" every ~10 min confirms workers ARE polling and healthy.
3. `systemctl list-units --type=service --state=running | grep -iE 'worker|task|dispatcher|sbos|gamma|crewai|executor'` → confirm which workers are alive (don't confuse "alive" with "working").
4. Fix = requeue overdue `at_risk` rows to `pending`, NOT restart workers:
   `UPDATE successbrian_os.tasks SET status='pending', updated_at=now() WHERE status='at_risk' AND ...;`
   (scope the WHERE by target_date/priority to avoid resurrecting everything at once.)

Key insight: "workers idle" and "workers down" are different diagnoses. Idle + 0 pending + large at_risk = requeue problem. Down/erroring services = service problem.
