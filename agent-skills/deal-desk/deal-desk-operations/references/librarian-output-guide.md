# Librarian Output Interpretation Guide

## What `lib/librarian.py` Reports

| Section | What It Does | Red Flags |
|---------|-------------|-----------|
| DE-DUP | Removes duplicate tasks | >1 per run suggests cron over-firing |
| CONFLICTS | Resolves conflicting tasks | Non-zero = pipeline contention |
| RECONCILE | Marks completed AI tasks | Should track completion |
| STALENESS | Finds overdue (>14d) tasks | Any = agent stuck |
| BACKUP INTEGRITY | Checks system health | See below |
| CLEANUP | Archives old learnings (>30d) | Archives per run |

## Backup Integrity Check Detail

`verify_backup_integrity()` checks two conditions:

1. **Ecosystem integrator freshness** — `agent_learnings` entries from `sbos_task_router` or `ecosystem_integrator` within last 12h. If stale, inserts HIGH priority Brian todo: "Check: ecosystem pipelines may be stuck".
2. **Learnings recorded today** — `agent_learnings` created today. If zero, inserts MEDIUM todo about recording pipeline.

### Ecosystem Integrator Staleness (Sep 2026)

**CONFIRMED DEAD (Sep 19 2026)**: Last `ecosystem_integrator` run was Aug 29 (21 days). No cron entry exists for it at `/home/successbrian/.hermes/profiles/altair/cron/jobs.json`. Script exists at `/home/dealsdesk/scripts/ecosystem_integrator.py` but is not scheduled.

`sbos_task_router` entries exist (last: Sep 18 16:00 UTC) but are also stale.

## Duplicate Todo Accumulation

**KNOWN ISSUE**: Each librarian run that detects stale pipelines inserts a new Brian todo (`Check: ecosystem pipelines may be stuck`) WITHOUT deduplicating against existing ones. Over repeated runs, these accumulate (14 duplicates observed Sep 19 2026).

**Manual cleanup**: Delete all but the most recent:
```sql
DELETE FROM brian_todo WHERE id IN (
  SELECT id FROM brian_todo 
  WHERE action = 'Check: ecosystem pipelines may be stuck' 
  AND notes LIKE '%ecosystem integrator run was%'
  ORDER BY id DESC LIMIT 13
);
```
