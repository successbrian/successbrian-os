# SBOS Nightly Progress Rollup

Runs daily at 01:00 CT via cron. Three-step procedure updating progress percentages across the SBOS hierarchy: Task → Project → Goal.

## Schema Location Pitfall

The `successbrian_os` schema lives in **`ecosystem_central`** database, NOT a separate `successbrian_os` database. The `altair.second_brain` and `altair.recheck_registry` tables are in `ecosystem_central.altair` schema — NOT in the `altair` PostgreSQL database.

```bash
# CORRECT — all SBOS tables are in ecosystem_central
sudo -n -u postgres psql -d ecosystem_central -c "SELECT * FROM successbrian_os.sbos_projects LIMIT 1;"

# WRONG — these will fail
sudo -n -u postgres psql -d altair -c "SELECT * FROM successbrian_os.sbos_projects;"     # no successbrian_os schema in altair DB
sudo -n -u postgres psql -d ecosystem_central -c "SELECT * FROM altair.second_brain;"   # wrong schema — it's ecosystem_central.altair
sudo -n -u postgres psql -d altair -c "SELECT * FROM second_brain;"                     # wrong DB — it's ecosystem_central.altair schema
```

## Step 1-2: Update Project Progress

For each project in `successbrian_os.sbos_projects`, calculate from `successbrian_os.tasks`:

```
completed_tasks / total_tasks * 100 = progress_pct
```

```sql
WITH task_counts AS (
    SELECT project_id, COUNT(*) AS total_tasks,
           COUNT(CASE WHEN status = 'completed' THEN 1 END) AS completed_tasks
    FROM successbrian_os.tasks WHERE project_id IS NOT NULL GROUP BY project_id
),
project_updates AS (
    UPDATE successbrian_os.sbos_projects p
    SET progress_pct = COALESCE(ROUND(tc.completed_tasks::numeric / NULLIF(tc.total_tasks, 0) * 100, 0), 0),
        updated_at = NOW()
    FROM task_counts tc WHERE tc.project_id = p.id
    AND COALESCE(ROUND(tc.completed_tasks::numeric / NULLIF(tc.total_tasks, 0) * 100, 0), 0) != p.progress_pct
    RETURNING p.id
)
SELECT COUNT(*) FROM project_updates;
```

## Step 3-4: Update Goal Progress

Goals get their progress from the `v_sbos_progress_rollup` view, which averages `projects.progress_pct` per goal:

```sql
-- v_sbos_progress_rollup definition:
-- SELECT g.id, g.title, COALESCE(round(avg(p.progress_pct), 2), 0), count(p.id)
-- FROM goals g LEFT JOIN projects p ON p.goal_id = g.id GROUP BY g.id, g.title;

WITH goal_updates AS (
    UPDATE successbrian_os.sbos_goals g
    SET progress_pct = v.computed_progress_pct, updated_at = NOW()
    FROM v_sbos_progress_rollup v WHERE v.goal_id = g.id
    AND v.computed_progress_pct != g.progress_pct
    RETURNING g.id
)
SELECT COUNT(*) FROM goal_updates;
```

## Step 5: Flag Stale Tasks

Tasks in `in_progress` or `pending` status with no update in 14+ days get `stale_flag = 'STALE_NO_UPDATE_14D'`:

```sql
WITH stale_flagged AS (
    UPDATE successbrian_os.tasks t
    SET stale_flag = 'STALE_NO_UPDATE_14D'
    WHERE t.status IN ('in_progress', 'pending')
    AND (t.updated_at IS NULL OR t.updated_at < NOW() - INTERVAL '14 days')
    AND (t.stale_flag IS NULL OR t.stale_flag != 'STALE_NO_UPDATE_14D')
    RETURNING t.id
)
SELECT COUNT(*) FROM stale_flagged;
```

**⚠️ PITFALL — stale_flag has two conventions:** The nightly rollup uses `STALE_NO_UPDATE_14D`. A separate process uses `stale_14d` (lowercase). Do NOT confuse them. Check both when querying stale counts. The authoritative pattern (with all-in-one transactional SQL) is in `references/sbos-successbrian_os-schema-sep17.md`.

## Typical Results (Sep 18 2026)

| Metric | Value |
|--------|-------|
| Projects total | 5,266 |
| Projects updated | 132 |
| Projects at 100% | 797 (was 929 — 132 crossed from complete→partial, likely new tasks seeded into completed projects) |
| Projects at 0% (no tasks) | 4,292 |
| Goals total | 5,171 |
| Goals updated | 0 (already in sync) |
| Goals at 100% | 237 |
| Goals at 0% | 4,927 |
| Stale tasks flagged | 0 (all eligible already flagged) |
| Integrity checks | All 7 passed |

## Typical Results (Sep 17 2026)

| Metric | Value |
|--------|-------|
| Projects total | 3,019 |
| Projects updated | 934 |
| Projects at 100% | 919 |
| Projects at 0% (no tasks) | 2,085 |
| Goals total | 2,924 |
| Goals updated | 244 |
| Goals at 100% | 237 |
| Goals at 0% | 2,680 |
| Stale tasks flagged | 4 |

## Common Alerts

- **2,085+ projects at 0%**: Normal for empty projects without tasks. If 1,000+ active projects are at 0%, run `create_tasks.py` to seed them.
- **Pipeline Counter STALE goals**: Multiple goals have "STALE" in their title with 200-340h since last run. These indicate dead pipeline counters — need investigation.
- **Holehe Daemon DEAD**: Critical enrichment infrastructure gap.
- **Enrichment alignment goals at 0%**: Cross-service alignment work that's stalled.

## Write-Back

After running, write a second_brain entry:

```sql
INSERT INTO ecosystem_central.altair.second_brain
    (topic, category, content, confidence, source, verification, expires_at, tags, session_id)
VALUES
    ('sbos-nightly-rollup-YYYY-MM-DD', 'pipeline_state',
     'SBOS Nightly Progress Rollup: X projects updated (avg Y%, Z complete), W goals updated, N stale tasks flagged.',
     'high', 'ecosystem_central.successbrian_os.sbos_projects/tasks/goals + v_sbos_progress_rollup',
     'direct_query', 'YYYY-MM-DD + 7 days', '{sbos, rollup, pipeline, progress}', 'session-id');
```