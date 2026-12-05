-- SBOS Nightly Progress Rollup Template
-- Usage: psql -h /var/run/postgresql -U successbrian -d ecosystem_central -f scripts/sbos-nightly-rollup.sql
-- Then run: psql -h /var/run/postgresql -U successbrian -d ecosystem_central -f scripts/verify-rollup-integrity.sql

BEGIN;

-- STEP 1: Update project progress_pct from task completion ratios
-- Projects with no tasks → 0%; projects with tasks → completed/total*100 (integer)
UPDATE successbrian_os.sbos_projects p
SET progress_pct = COALESCE(rollup.completed_pct, 0),
    updated_at = NOW()
FROM (
    SELECT
        t.project_id,
        CASE
            WHEN COUNT(*) = 0 THEN 0
            ELSE (COUNT(CASE WHEN t.status = 'completed' THEN 1 END) * 100 / COUNT(*))
        END AS completed_pct
    FROM successbrian_os.tasks t
    WHERE t.project_id IS NOT NULL
    GROUP BY t.project_id
) rollup
WHERE p.id = rollup.project_id;

-- STEP 2: Update goal progress_pct from v_sbos_progress_rollup
UPDATE successbrian_os.sbos_goals g
SET progress_pct = CASE
    WHEN r.computed_progress_pct IS NOT NULL THEN CAST(r.computed_progress_pct AS INTEGER)
    ELSE 0
END,
    updated_at = NOW()
FROM public.v_sbos_progress_rollup r
WHERE g.id = r.goal_id;

-- STEP 3: Flag stale tasks (in_progress or pending, no update > 14 days)
UPDATE successbrian_os.tasks
SET stale_flag = NULL
WHERE status IN ('in_progress', 'pending')
  AND (updated_at >= NOW() - INTERVAL '14 days' OR updated_at IS NULL);

UPDATE successbrian_os.tasks
SET stale_flag = 'STALE_NO_UPDATE_14D'
WHERE status IN ('in_progress', 'pending')
  AND updated_at < NOW() - INTERVAL '14 days';

COMMIT;
