# SBOS Live Schema and Verification Pattern

Session-specific reference from the Sep 2026 initiative/automation build. Use this when creating or modifying SBOS database objects.

## Schema-first rule

Never infer column names from an older skill, an earlier migration, or a table name. Inspect the live schema first:

```sql
SELECT column_name, data_type
FROM information_schema.columns
WHERE table_schema = 'public'
  AND table_name IN ('initiatives', 'goals', 'sbostasks', 'calendar_events')
ORDER BY table_name, ordinal_position;
```

Current mappings observed in `ecosystem_central.public`:

- `initiatives`: `id`, `name`, `description`, `type`, `status`, `priority`, `progress_pct`, ...
- `goals`: `id`, `title`, `description`, `status`, `priority`, `initiative_id`, `progress_pct`, ...
- `sbostasks`: has a check constraint on `source_entity_type`; use only values accepted by the live constraint. Do not assume `auto`, `task`, or another label is valid without checking.
- `calendar_events`: do not assume permissions or columns are writable by the application role; verify `INSERT`/`UPDATE` privileges and exact columns before writing.

## Safe SQL and insertion practice

1. Run `information_schema.columns` before every new insert/update script.
2. Inspect check constraints and foreign keys before constructing values.
3. Use parameterized SQL or a heredoc passed to `psql` as one quoted argument; avoid shell string interpolation that can break on quotes or parentheses.
4. Use `ON CONFLICT DO NOTHING` for idempotency, then verify the actual number inserted rather than trusting a successful exit code.
5. Keep verification output narrow: query only the rows created/changed, not the entire table.

## Verification protocol

A working artifact requires both execution and independent evidence:

1. Execute the build/fix script and capture its exit code and stderr.
2. Query the target tables directly and count only the intended IDs/rows.
3. Verify relationships, not just parent rows: initiative → goal → task links.
4. Check rollup/recompute state and duplicate triggers/views/materialized views separately.
5. Use the Hermes `cronjob` tool for cron inventory; `cronjob` is not a shell command and `subprocess.run("cronjob list")` is not a valid check.
6. Delete temporary verification scripts after use.

Do not mark a task complete when the evidence shows partial success. In the Sep 2026 automation build, 25 intended tasks were attempted but only 1 insert passed because `source_entity_type='auto'` violated the live check constraint; the correct next action is to inspect the constraint and retry with an accepted value, then verify counts. Likewise, a verification script reporting `26/27` failures is not “all layers verified.”

## Recommended verification queries

```sql
-- Parent rows
SELECT id, name, type, progress_pct
FROM public.initiatives
WHERE id BETWEEN 18 AND 22;

-- Linked goals
SELECT id, title, initiative_id, progress_pct
FROM public.goals
WHERE id BETWEEN 40 AND 56;

-- Task coverage
SELECT goal_id, COUNT(*)
FROM sbostasks
WHERE goal_id BETWEEN 40 AND 56
GROUP BY goal_id
ORDER BY goal_id;

-- Trigger duplication
SELECT tgrelid::regclass AS table_name, tgname, pg_get_triggerdef(oid)
FROM pg_trigger
WHERE NOT tgisinternal
  AND tgrelid IN ('public.goals'::regclass, 'public.projects'::regclass, 'public.initiatives'::regclass);
```

## Reporting rule

Report exact evidence: counts, IDs, pass/fail checks, and blockers. If a verification suite is ad hoc, label it `ad-hoc verification`; do not substitute a plausible summary for the failed check. If a live schema differs from the skill, patch the skill with the verified mapping and add the session-specific reference.