-- verify-rollup-integrity.sql
-- SBOS Nightly Progress Rollup verification — Sep 17 2026
-- Reusable: run after ANY batch progress_pct update to confirm integrity.
-- Usage: psql -h /var/run/postgresql -U successbrian -d ecosystem_central -f verify-rollup-integrity.sql

\echo '=== CHECK 1: Projects have valid progress_pct (0-100) ==='
SELECT count(*) AS invalid_projects FROM successbrian_os.sbos_projects WHERE progress_pct < 0 OR progress_pct > 100;

\echo '=== CHECK 2: Goals have valid progress_pct (0-100) ==='
SELECT count(*) AS invalid_goals FROM successbrian_os.sbos_goals WHERE progress_pct < 0 OR progress_pct > 100;

\echo '=== CHECK 3: Goal progress matches v_sbos_progress_rollup ==='
SELECT count(*) AS mismatches FROM successbrian_os.sbos_goals g
JOIN public.v_sbos_progress_rollup v ON v.goal_id = g.id
WHERE g.progress_pct IS DISTINCT FROM COALESCE(v.computed_progress_pct::integer, 0);

\echo '=== CHECK 4: No unflagged stale in_progress/pending >14d ==='
SELECT count(*) AS unflagged_stale FROM successbrian_os.tasks
WHERE status IN ('in_progress','pending')
  AND COALESCE(stale_flag, '') = ''
  AND updated_at < NOW() - INTERVAL '14 days';

\echo '=== CHECK 5: Stale tasks accounted for ==='
SELECT status, stale_flag, count(*) FROM successbrian_os.tasks
WHERE status IN ('in_progress','pending')
GROUP BY status, stale_flag ORDER BY status, stale_flag;

\echo '=== CHECK 6: Project distribution ==='
SELECT
    CASE WHEN progress_pct = 0 THEN 'zero'
         WHEN progress_pct = 100 THEN 'complete'
         ELSE 'partial' END AS bucket, count(*) AS cnt
FROM successbrian_os.sbos_projects
GROUP BY CASE
    WHEN progress_pct = 0 THEN 'zero'
    WHEN progress_pct = 100 THEN 'complete'
    ELSE 'partial' END;

\echo '=== CHECK 7: Stale tasks have project_id or are orphaned ==='
SELECT count(*) AS stale_with_project FROM successbrian_os.tasks t
LEFT JOIN successbrian_os.sbos_projects p ON p.id = t.project_id
WHERE t.status IN ('in_progress','pending') AND t.stale_flag <> '' AND t.project_id IS NOT NULL;
SELECT count(*) AS stale_without_project FROM successbrian_os.tasks t
LEFT JOIN successbrian_os.sbos_projects p ON p.id = t.project_id
WHERE t.status IN ('in_progress','pending') AND t.stale_flag <> '' AND t.project_id IS NULL;