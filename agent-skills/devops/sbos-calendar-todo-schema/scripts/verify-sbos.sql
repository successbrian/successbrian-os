-- Ad-hoc verification script for SBOS Phase 1+2
-- Run: psql -h 127.0.0.1 -U successbrian -d ecosystem_central -f verify-sbos.sql

-- 1. calendar_events table exists with all required columns
SELECT '1: calendar_events columns' AS check_name,
    COUNT(*) AS found,
    CASE WHEN COUNT(*) = 24 THEN 'PASS' ELSE 'FAIL (found ' || COUNT(*) || ')' END AS result
FROM pg_attribute a
JOIN pg_class c ON a.attrelid = c.oid
JOIN pg_namespace n ON c.relnamespace = n.oid
WHERE n.nspname='public' AND c.relname='calendar_events' AND a.attnum > 0 AND NOT a.attisdropped;

-- 2. calendar_events has FK constraints
SELECT '2: calendar_events FKs' AS check_name,
    COUNT(*) AS found,
    CASE WHEN COUNT(*) = 5 THEN 'PASS' ELSE 'FAIL (found ' || COUNT(*) || ')' END AS result
FROM pg_constraint c
JOIN pg_class cl ON c.conrelid = cl.oid
JOIN pg_namespace n ON cl.relnamespace = n.oid
WHERE n.nspname='public' AND cl.relname='calendar_events' AND c.contype = 'f';

-- 3. calendar_events has trigger
SELECT '3: calendar_events trigger' AS check_name,
    COUNT(*) AS found,
    CASE WHEN COUNT(*) >= 1 THEN 'PASS' ELSE 'FAIL' END AS result
FROM pg_trigger t
JOIN pg_class c ON t.tgrelid = c.oid
JOIN pg_namespace n ON c.relnamespace = n.oid
WHERE n.nspname='public' AND c.relname='calendar_events' AND NOT t.tgisinternal;

-- 4. calendar_events has indexes
SELECT '4: calendar_events indexes' AS check_name,
    COUNT(*) AS found,
    CASE WHEN COUNT(*) >= 4 THEN 'PASS' ELSE 'FAIL (found ' || COUNT(*) || ')' END AS result
FROM pg_indexes WHERE schemaname='public' AND tablename='calendar_events';

-- 5. initiatives new columns
SELECT '5: initiatives new columns' AS check_name,
    COUNT(*) AS found,
    CASE WHEN COUNT(*) = 4 THEN 'PASS' ELSE 'FAIL (found ' || COUNT(*) || ')' END AS result
FROM pg_attribute a
JOIN pg_class c ON a.attrelid = c.oid
JOIN pg_namespace n ON c.relnamespace = n.oid
WHERE n.nspname='public' AND c.relname='initiatives' AND a.attnum > 0 AND NOT a.attisdropped
AND a.attname IN ('graph_node_id','target_date','progress_pct','success_metrics');

-- 6. brian_goals new columns
SELECT '6: brian_goals new columns' AS check_name,
    COUNT(*) AS found,
    CASE WHEN COUNT(*) = 5 THEN 'PASS' ELSE 'FAIL (found ' || COUNT(*) || ')' END AS result
FROM pg_attribute a
JOIN pg_class c ON a.attrelid = c.oid
JOIN pg_namespace n ON c.relnamespace = n.oid
WHERE n.nspname='public' AND c.relname='brian_goals' AND a.attnum > 0 AND NOT a.attisdropped
AND a.attname IN ('initiative_id','parent_goal_id','graph_node_id','start_date','source');

-- 7. projects new columns
SELECT '7: projects new columns' AS check_name,
    COUNT(*) AS found,
    CASE WHEN COUNT(*) = 5 THEN 'PASS' ELSE 'FAIL (found ' || COUNT(*) || ')' END AS result
FROM pg_attribute a
JOIN pg_class c ON a.attrelid = c.oid
JOIN pg_namespace n ON c.relnamespace = n.oid
WHERE n.nspname='public' AND c.relname='projects' AND a.attnum > 0 AND NOT a.attisdropped
AND a.attname IN ('initiative_id','start_date','target_date','graph_node_id','lead_agent');

-- 8. tasks new columns
SELECT '8: tasks new columns' AS check_name,
    COUNT(*) AS found,
    CASE WHEN COUNT(*) = 7 THEN 'PASS' ELSE 'FAIL (found ' || COUNT(*) || ')' END AS result
FROM pg_attribute a
JOIN pg_class c ON a.attrelid = c.oid
JOIN pg_namespace n ON c.relnamespace = n.oid
WHERE n.nspname='public' AND c.relname='tasks' AND a.attnum > 0 AND NOT a.attisdropped
AND a.attname IN ('initiative_id','project_id','goal_id','start_date','dependency_ids','graph_node_id','owner_agent');

-- 9. brian_todo new columns
SELECT '9: brian_todo new columns' AS check_name,
    COUNT(*) AS found,
    CASE WHEN COUNT(*) = 8 THEN 'PASS' ELSE 'FAIL (found ' || COUNT(*) || ')' END AS result
FROM pg_attribute a
JOIN pg_class c ON a.attrelid = c.oid
JOIN pg_namespace n ON c.relnamespace = n.oid
WHERE n.nspname='public' AND c.relname='brian_todo' AND a.attnum > 0 AND NOT a.attisdropped
AND a.attname IN ('task_id','initiative_id','project_id','goal_id','start_date','graph_node_id','source_ref','worker_type');

-- 10. brian_goals all linked to initiatives
SELECT '10: brian_goals linked to initiatives' AS check_name,
    COUNT(*) FILTER (WHERE initiative_id IS NOT NULL) AS linked,
    COUNT(*) AS total,
    CASE WHEN COUNT(*) FILTER (WHERE initiative_id IS NOT NULL) = COUNT(*) THEN 'PASS' ELSE 'FAIL' END AS result
FROM public.brian_goals;

-- 11. projects status 'pending' exists (migration worked)
SELECT '11: projects pending status' AS check_name,
    COUNT(*) FILTER (WHERE status = 'pending') AS pending_count,
    COUNT(*) FILTER (WHERE status = 'planning') AS planning_remaining,
    CASE WHEN COUNT(*) FILTER (WHERE status = 'planning') = 0 THEN 'PASS' ELSE 'FAIL' END AS result
FROM public.projects;

-- 12. calendar_events has data
SELECT '12: calendar_events populated' AS check_name,
    COUNT(*) AS event_count,
    CASE WHEN COUNT(*) >= 50 THEN 'PASS' ELSE 'FAIL' END AS result
FROM public.calendar_events;

-- 13. projects CHECK constraint includes pending
SELECT '13: projects check constraint' AS check_name,
    CASE WHEN EXISTS (
        SELECT 1 FROM pg_constraint c
        JOIN pg_class cl ON c.conrelid = cl.oid
        JOIN pg_namespace n ON cl.relnamespace = n.oid
        WHERE n.nspname='public' AND cl.relname='projects' AND c.conname='projects_status_check'
        AND pg_get_constraintdef(c.oid) ILIKE '%pending%'
    ) THEN 'PASS' ELSE 'FAIL' END AS result;

-- 14. Graph edges intact (not corrupted by changes)
SELECT '14: graph edges intact' AS check_name,
    COUNT(*) AS edges,
    CASE WHEN COUNT(*) >= 90 THEN 'PASS' ELSE 'FAIL' END AS result
FROM public.graph_edges;

-- 15. brian_todo FK constraints exist
SELECT '15: brian_todo FKs' AS check_name,
    COUNT(*) AS fk_count,
    CASE WHEN COUNT(*) >= 5 THEN 'PASS' ELSE 'FAIL (found ' || COUNT(*) || ')' END AS result
FROM pg_constraint c
JOIN pg_class cl ON c.conrelid = cl.oid
JOIN pg_namespace n ON cl.relnamespace = n.oid
WHERE n.nspname='public' AND cl.relname='brian_todo' AND c.contype = 'f';

SELECT '=== AD-HOC VERIFICATION COMPLETE ===' AS status;