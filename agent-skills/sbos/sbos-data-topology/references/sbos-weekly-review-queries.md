---
title: SBOS Weekly Review SQL Queries
description: Exact queries used for the Sunday 10:00am CT weekly review task
discovered: 2026-09-20
---

# SBOS Weekly Review — Verified SQL Queries

Database: `ecosystem_central` (user: `successbrian`)
Schema: `successbrian_os`

## Views Used

| View | Purpose |
|------|---------|
| `successbrian_os.v_sbos_stale_tasks` | Find stale tasks by status + days since update |
| `successbrian_os.v_sbos_stale_projects` | Find projects with 0 active tasks |
| `successbrian_os.v_sbos_progress_rollup` | Compute goal progress from task completion |

---

## Step 1: Archive Stale Tasks (>30 days, stale_pending/stale_overdue)

```sql
WITH stale_tasks AS (
  SELECT task_id
  FROM successbrian_os.v_sbos_stale_tasks
  WHERE (status = 'stale_pending' OR status = 'stale_overdue')
    AND days_since_update > 30
)
UPDATE successbrian_os.tasks
SET status = 'archived', updated_at = NOW()
FROM stale_tasks
WHERE successbrian_os.tasks.id = stale_tasks.task_id
RETURNING id;
```

**Note:** View uses `task_id` column; table uses `id`. Join on `tasks.id = v_sbos_stale_tasks.task_id`.

---

## Step 2: Flag Projects with Zero Active Tasks

```sql
SELECT COUNT(*) as projects_with_zero_active_tasks
FROM successbrian_os.v_sbos_stale_projects
WHERE active_tasks = 0;
```

---

## Step 3: Update Goal Progress for Goals with Active Tasks

```sql
WITH goal_updates AS (
  SELECT g.id as goal_id, gp.computed_progress_pct
  FROM successbrian_os.sbos_goals g
  JOIN successbrian_os.v_sbos_progress_rollup gp ON g.id = gp.goal_id
  WHERE gp.active_tasks > 0 AND gp.computed_progress_pct IS NOT NULL
)
UPDATE successbrian_os.sbos_goals
SET progress_pct = ROUND(goal_updates.computed_progress_pct)::integer, updated_at = NOW()
FROM goal_updates
WHERE successbrian_os.sbos_goals.id = goal_updates.goal_id
RETURNING id, progress_pct;
```

**Note:** Skip null `computed_progress_pct` — violates NOT NULL constraint on `progress_pct`.

---

## Step 4: Re-prioritize Stalled in_progress Tasks (>14 days no update)

```sql
WITH stalled_tasks AS (
  SELECT task_id
  FROM successbrian_os.v_sbos_stale_tasks
  WHERE status = 'stalled_in_progress'
)
UPDATE successbrian_os.tasks
SET status = 'backlog', updated_at = NOW()
FROM stalled_tasks
WHERE successbrian_os.tasks.id = stalled_tasks.task_id
RETURNING successbrian_os.tasks.id;
```

Alternative direct query (if view stale_reason not computed):
```sql
UPDATE successbrian_os.tasks
SET status = 'backlog', updated_at = NOW()
WHERE status = 'in_progress'
  AND updated_at < NOW() - INTERVAL '14 days'
RETURNING id;
```

---

## Step 5: Verify Completed Tasks

```sql
SELECT COUNT(*) as completed_tasks_count
FROM successbrian_os.tasks
WHERE status = 'completed';
```

---

## Step 6: Verify Counts After Changes

```sql
-- Stale pending/overdue >30d
SELECT COUNT(*) FROM successbrian_os.v_sbos_stale_tasks
WHERE (status = 'stale_pending' OR status = 'stale_overdue')
  AND days_since_update > 30;

-- Zero-active-task projects
SELECT COUNT(*) FROM successbrian_os.v_sbos_stale_projects WHERE active_tasks = 0;

-- Goals with progress > 0 and active tasks
SELECT COUNT(*) FROM successbrian_os.sbos_goals
WHERE progress_pct > 0
  AND id IN (SELECT goal_id FROM successbrian_os.v_sbos_progress_rollup WHERE active_tasks > 0);
```

---

## Schema Reference (verified 2026-09-20)

### successbrian_os.tasks
| Column | Type | Default |
|--------|------|---------|
| id | bigint | nextval('successbrian_os.tasks_id_seq') |
| assigned_to | text | not null |
| assigned_by | text | not null |
| title | text | not null |
| description | text | |
| priority | text | 'normal' |
| status | text | 'pending' |
| source_outbox_id | bigint | |
| completed_at | timestamptz | |
| created_at | timestamptz | now() |
| goal_id | integer | |
| project_id | integer | |
| target_date | date | |
| original_date | date | |
| gate_key | text | |
| progress_pct | integer | 0 |
| estimated_hours | numeric | |
| actual_hours | numeric | |
| task_notes | text | |
| updated_at | timestamptz | |
| stale_flag | text | |

### successbrian_os.sbos_goals
| Column | Type | Default |
|--------|------|---------|
| id | integer | nextval |
| goal_name | text | not null |
| slug | text | not null |
| initiative_id | integer | not null |
| goal_description | text | |
| priority | text | not null |
| status | text | not null |
| target_date | date | not null |
| original_date | date | not null |
| initiative_phase | integer | not null |
| lead_agent | text | not null |
| progress_pct | integer | not null (NO NULL!) |
| health_config | jsonb | |
| review_interval_days | integer | |
| review_notes | text | |
| created_at | timestamptz | now() |
| updated_at | timestamptz | now() |
| completed_at | timestamptz | |

### successbrian_os.sbos_projects
| Column | Type | Default |
|--------|------|---------|
| id | integer | nextval |
| goal_id | integer | not null |
| project_name | text | not null |
| phase | integer | 1 |
| description | text | |
| status | text | 'planning' |
| priority | text | 'medium' |
| target_date | date | |
| original_date | date | |
| gate_key | text | |
| lead_agent | text | |
| progress_pct | integer | 0 |
| notes | text | |
| created_at | timestamptz | now() |
| updated_at | timestamptz | now() |
| completed_at | timestamptz | |

---

## Connection Command

```bash
psql -h /var/run/postgresql -U successbrian -d ecosystem_central
```

**DO NOT** use `-d successbrian_os` — that database does not exist.