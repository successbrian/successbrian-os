# Nightly Progress Rollup Reference

## Canonical workflow

The nightly rollup is a write-bearing maintenance job, so verify the live schema before running it and use one transaction for the project, goal, and stale-task updates.

1. Inspect `successbrian_os.sbos_projects`, `successbrian_os.sbos_goals`, `successbrian_os.tasks`, and `successbrian_os.v_sbos_progress_rollup` in `ecosystem_central`.
2. Compute each project's progress as `completed_tasks / total_tasks * 100`, rounded to the integer `progress_pct` column.
3. Count a task as completed when `status IN ('completed', 'archived') OR completed_at IS NOT NULL`.
4. Count only tasks with `project_id` matching the project. A project with no linked tasks is 0%, not NULL.
5. Update `sbos_projects.progress_pct` only when the calculated value differs (`IS DISTINCT FROM`) so the run is idempotent.
6. For goals, use `v_sbos_progress_rollup.computed_progress_pct` directly. The view may return NULL for goals with no projects; coalesce that to 0 before writing to the integer column.
7. Optionally flag stale work only for the requested statuses. The current nightly prompt uses `in_progress` and `pending`; do not silently broaden this to `at_risk` unless the prompt or policy explicitly changes.
8. Stale criterion: `updated_at IS NULL OR updated_at < NOW() - INTERVAL '14 days'`. Set `stale_flag = 'STALE_NO_UPDATE_14D'` only when it is not already set.
9. Commit once, then verify project values, goal values, stale-flag counts, and that no unintended rows changed.

## Safe SQL shape

Use CTEs to calculate before updating, and return counts plus changed IDs for audit output. Keep the SQL in a temporary file and run it with `psql -f` when quoting becomes non-trivial; remove the file afterward.

```sql
BEGIN;

WITH task_stats AS (
  SELECT project_id,
         COUNT(*) AS total_tasks,
         COUNT(*) FILTER (
           WHERE status IN ('completed', 'archived')
              OR completed_at IS NOT NULL
         ) AS completed_tasks
  FROM successbrian_os.tasks
  WHERE project_id IS NOT NULL
  GROUP BY project_id
),
project_rollup AS (
  SELECT p.id AS project_id,
         COALESCE(ROUND(100.0 * s.completed_tasks / NULLIF(s.total_tasks, 0), 0), 0)::integer
           AS progress_pct
  FROM successbrian_os.sbos_projects p
  LEFT JOIN task_stats s ON s.project_id = p.id
),
project_updates AS (
  UPDATE successbrian_os.sbos_projects p
  SET progress_pct = r.progress_pct
  FROM project_rollup r
  WHERE p.id = r.project_id
    AND p.progress_pct IS DISTINCT FROM r.progress_pct
  RETURNING p.id
),
goal_rollup AS (
  SELECT g.id AS goal_id,
         COALESCE(ROUND(v.computed_progress_pct), 0)::integer AS progress_pct
  FROM successbrian_os.sbos_goals g
  LEFT JOIN successbrian_os.v_sbos_progress_rollup v ON v.goal_id = g.id
),
goal_updates AS (
  UPDATE successbrian_os.sbos_goals g
  SET progress_pct = r.progress_pct
  FROM goal_rollup r
  WHERE g.id = r.goal_id
    AND g.progress_pct IS DISTINCT FROM r.progress_pct
  RETURNING g.id
),
stale_updates AS (
  UPDATE successbrian_os.tasks t
  SET stale_flag = 'STALE_NO_UPDATE_14D'
  WHERE t.status IN ('in_progress', 'pending')
    AND (t.updated_at IS NULL OR t.updated_at < NOW() - INTERVAL '14 days')
    AND t.stale_flag IS DISTINCT FROM 'STALE_NO_UPDATE_14D'
  RETURNING t.id
)
SELECT (SELECT COUNT(*) FROM project_updates) AS projects_updated,
       (SELECT COUNT(*) FROM goal_updates) AS goals_updated,
       (SELECT COUNT(*) FROM stale_updates) AS tasks_flagged;

COMMIT;
```

## Lessons from the 2026-09-11 run

- Live schema verification showed the canonical tables are under `successbrian_os`; `public.tasks` is a different table and must not be used for this rollup.
- The live view definition confirms `computed_progress_pct` is the authoritative goal rollup value, even though an older skill description said to average project percentages. The view is the source of truth for this job.
- `computed_progress_pct` can be NULL for goals without linked projects. Treat NULL as 0 for the integer destination, but report the distinction if it matters.
- The run changed 1,201 stale-task flags and changed no project or goal percentages. That is a real delta and should be reported; a run with zero changed rows should emit exactly `[SILENT]`.
- Post-write verification must compare calculated expectations to stored values, not merely trust `COMMIT` or row counts.
