# SBOS operational tables in ecosystem_central.successbrian_os (verified Sep 17 2026)

The LIVE SBOS graph/rollup tables live in `ecosystem_central.successbrian_os` schema, NOT in `ecosystem_central.public`.
The `public` schema has graph/planning tables (goals, initiatives, graph_nodes, inv_builds — see `ecosystem-central-public-sbos-tables.md`).
The `successbrian_os` schema has the operational rollup tables. **Do not confuse the two.**

## Table map

### successbrian_os.sbos_projects
Columns: id, goal_id (FK→sbos_goals.id), project_name, phase, description, status, priority,
target_date, original_date, gate_key, lead_agent, **progress_pct** (integer, default 0),
notes, created_at, updated_at, completed_at,
outreach_daily_target, outreach_sent_today, outreach_opens_today, outreach_clicks_today,
outreach_confirmed_today, last_outreach_sync.
- progress_pct is integer (0-100), NOT numeric. Calculated from task completion rate.
- status IN ('planning','active','completed','archived').

### successbrian_os.sbos_goals
Columns: id, goal_name (NOT title/name), goal_slug, category, description, priority, status,
target_date, original_date, days_to_push, owner_agent, gate_key, parent_goal_id, phase,
**progress_pct** (integer, default 0), hours_invested, success_metrics (jsonb), notes,
created_at, updated_at, completed_at, current_revenue, current_month_deals,
last_revenue_update, outreach_sent_total, outreach_opens_total, outreach_confirmed_total,
revenue_today, revenue_total, tracking_source, initiative_id (FK→initiatives.id).
- Goal title is `goal_name`, NOT `title` (public.goals uses `title`).
- status IN ('planning','active','in_progress','at_risk','blocked','completed','cancelled').
- priority IN ('critical','high','medium','low').

### successbrian_os.tasks
Columns: id (bigint), assigned_to, assigned_by, title, description, priority, status,
source_outbox_id, completed_at, created_at, goal_id, project_id, target_date, original_date,
gate_key, **progress_pct** (integer, default 0), estimated_hours, actual_hours, task_notes,
updated_at, **stale_flag** (text, default '').
- status IN ('backlog','todo','in_progress','in_review','done','cancelled','blocked').
- stale_flag: '' (not stale), 'STALE_NO_UPDATE_14D' (flagged by nightly rollup), 'stale_14d' (flagged by other process).
- Task→Project link via `project_id` (nullable). Task→Goal link via `goal_id` (nullable).

### public.v_sbos_progress_rollup (view in public schema)
Columns: goal_id, goal_title, computed_progress_pct (numeric), project_count.
- Computed from task status weighted scoring across all projects per goal.
- USE THIS for goal.progress_pct source-of-truth — do NOT recompute manually.

## Key patterns

### Project progress calculation
```sql
-- Completed tasks / total tasks * 100 per project
SELECT project_id,
    COUNT(*) AS total_tasks,
    COUNT(*) FILTER (WHERE status = 'completed') AS completed_tasks,
    ROUND(COUNT(*) FILTER (WHERE status = 'completed')::numeric / NULLIF(COUNT(*), 0) * 100, 0)::integer AS progress_pct
FROM successbrian_os.tasks
WHERE project_id IS NOT NULL
GROUP BY project_id;
```

### Nightly rollup (all-in-one)
```sql
BEGIN;
CREATE TEMP TABLE rollup_project_changes (id integer, old_pct integer, new_pct integer) ON COMMIT DROP;
CREATE TEMP TABLE rollup_goal_changes (id integer, old_pct numeric, new_pct numeric) ON COMMIT DROP;
CREATE TEMP TABLE stale_flagged_tasks (id bigint, title text, status text, updated_at timestamptz) ON COMMIT DROP;

-- Step 1+2: Update project progress from task completion
WITH project_task_counts AS (
    SELECT project_id, count(*) AS total_tasks, count(*) FILTER (WHERE status = 'completed') AS completed_tasks
    FROM successbrian_os.tasks WHERE project_id IS NOT NULL GROUP BY project_id
),
project_progress AS (
    SELECT p.id, COALESCE(ROUND((ptc.completed_tasks::numeric / NULLIF(ptc.total_tasks, 0) * 100), 0)::integer, 0) AS new_progress
    FROM successbrian_os.sbos_projects p LEFT JOIN project_task_counts ptc ON ptc.project_id = p.id
),
updated_projects AS (
    UPDATE successbrian_os.sbos_projects p SET progress_pct = pp.new_progress, updated_at = NOW()
    FROM project_progress pp WHERE p.id = pp.id AND p.progress_pct IS DISTINCT FROM pp.new_progress
    RETURNING p.id, p.progress_pct AS old_pct, pp.new_progress AS new_pct
)
INSERT INTO rollup_project_changes SELECT id, old_pct, new_pct FROM updated_projects;

-- Step 3+4: Update goal progress from rollup view
INSERT INTO rollup_goal_changes (id, old_pct, new_pct)
SELECT g.id, g.progress_pct, COALESCE(v.computed_progress_pct::integer, 0)
FROM successbrian_os.sbos_goals g JOIN public.v_sbos_progress_rollup v ON v.goal_id = g.id
WHERE g.progress_pct IS DISTINCT FROM COALESCE(v.computed_progress_pct::integer, 0);
UPDATE successbrian_os.sbos_goals g SET progress_pct = COALESCE(v.computed_progress_pct::integer, 0), updated_at = NOW()
FROM public.v_sbos_progress_rollup v WHERE g.id = v.goal_id AND g.progress_pct IS DISTINCT FROM COALESCE(v.computed_progress_pct::integer, 0);

-- Step 5: Flag stale tasks
INSERT INTO stale_flagged_tasks SELECT t.id, t.title, t.status, t.updated_at
FROM successbrian_os.tasks t
WHERE t.status IN ('in_progress','pending') AND t.updated_at < NOW() - INTERVAL '14 days' AND COALESCE(t.stale_flag,'') = '';
UPDATE successbrian_os.tasks t SET stale_flag = 'STALE_NO_UPDATE_14D', updated_at = NOW() FROM stale_flagged_tasks sf WHERE t.id = sf.id;

COMMIT;
```

### Post-rollup verification
Run `scripts/verify-rollup-integrity.sql` after any batch progress update:
```bash
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -f scripts/verify-rollup-integrity.sql
```

## Common traps
- **successbrian_os ≠ public**: Both schemas exist in `ecosystem_central`. The view `public.v_sbos_progress_rollup` references tables in `successbrian_os` via qualified names. Querying `sbos_goals` without schema qualification from a Python script fails (psycopg2 defaults to `public`).
- **Temp tables need explicit BEGIN**: `CREATE TEMP TABLE ... ON COMMIT DROP` requires a transaction block (`BEGIN; ... COMMIT;`). Without BEGIN, temp tables auto-drop immediately.
- **progress_pct is integer**: The view returns `numeric` — cast with `::integer` before storing.
- **stale_flag has TWO conventions**: `STALE_NO_UPDATE_14D` (nightly rollup) and `stale_14d` (other process). Check both when querying stale counts.
