-- Enhanced SBOS Rollup Verification — checks task-derived accuracy
-- Run AFTER sbos-nightly-rollup.sql to confirm all values are correct.
-- Unlike scripts/verify-rollup-integrity.sql, this verifies project progress
-- actually matches the task completion calculation (not just range validity).
-- Usage: psql -h /var/run/postgresql -U successbrian -d ecosystem_central -f references/sbos-rollup-verification-enhanced.sql
-- Expected: all rows return 0.

WITH task_progress AS (
  SELECT project_id,
    (COUNT(CASE WHEN status='completed' THEN 1 END) * 100 / COUNT(*)) AS calc_pct
  FROM successbrian_os.tasks
  WHERE project_id IS NOT NULL
  GROUP BY project_id
),
project_mismatches AS (
  SELECT p.id AS project_id, p.progress_pct AS stored, COALESCE(t.calc_pct, 0) AS expected
  FROM successbrian_os.sbos_projects p
  LEFT JOIN task_progress t ON t.project_id = p.id
  WHERE p.progress_pct != COALESCE(t.calc_pct, 0)
),
goal_mismatches AS (
  SELECT g.id AS goal_id, g.progress_pct AS stored, CAST(r.computed_progress_pct AS INTEGER) AS expected
  FROM successbrian_os.sbos_goals g
  JOIN public.v_sbos_progress_rollup r ON r.goal_id = g.id
  WHERE g.progress_pct != CAST(r.computed_progress_pct AS INTEGER)
)
SELECT 'projects_task_accuracy' AS check, COUNT(*) AS invalid FROM project_mismatches
UNION ALL
SELECT 'goals_view_consistency', COUNT(*) FROM goal_mismatches
UNION ALL
SELECT 'stale_inprogress_unflagged', COUNT(*) FROM successbrian_os.tasks
WHERE status IN ('in_progress','pending')
  AND updated_at < NOW() - INTERVAL '14 days'
  AND (stale_flag IS NULL OR stale_flag != 'STALE_NO_UPDATE_14D')
UNION ALL
SELECT 'null_project_progress', COUNT(*) FROM successbrian_os.sbos_projects WHERE progress_pct IS NULL
UNION ALL
SELECT 'null_goal_progress', COUNT(*) FROM successbrian_os.sbos_goals WHERE progress_pct IS NULL;
