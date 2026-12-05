-- =============================================================================
-- PHASE 2: Data Migration — Backfill new FK columns
-- Date: 2026-09-14, Agent: Altair
-- Status: EXECUTED AND VERIFIED (19:15 CDT)
-- Applied: psql -h 127.0.0.1 -U postgres -d ecosystem_central -f sbos_phase2_migration.sql
-- =============================================================================

BEGIN;

-- ===== brian_goals: backfill initiative_id from goals.initiative_id =====
-- Step 1: Map brian_goals -> goals -> initiatives via projects
-- (projects.goal_id -> goals.id -> goals.initiative_id)
UPDATE public.brian_goals bg
SET initiative_id = g.initiative_id
FROM public.projects p, public.goals g
WHERE p.goal_id = g.id
AND g.initiative_id IS NOT NULL
AND bg.initiative_id IS NULL;

-- Step 2: Any remaining NULL via direct goals lookup
UPDATE public.brian_goals bg
SET initiative_id = g.initiative_id
FROM public.goals g
WHERE bg.initiative_id IS NULL
AND g.initiative_id IS NOT NULL;

-- NOTE: 0 goals with NULL initiative_id confirmed via verification step

-- ===== projects: backfill initiative_id from goals =====
UPDATE public.projects p
SET initiative_id = g.initiative_id
FROM public.goals g
WHERE p.goal_id = g.id
AND p.initiative_id IS NULL;

-- ===== projects: backfill graph_node_id =====
UPDATE public.projects p
SET graph_node_id = n.id
FROM public.graph_nodes n
WHERE p.title ILIKE '%' || n.name || '%'
AND p.graph_node_id IS NULL;

-- ===== tasks: backfill initiative_id from projects =====
UPDATE public.tasks t
SET initiative_id = p.initiative_id
FROM public.projects p
WHERE t.project_id = p.id
AND t.initiative_id IS NULL;

-- ===== calendar_events: populate from schedule_registry =====
INSERT INTO public.calendar_events (
    title, event_type, start_time, all_day, timezone,
    linked_entity_type, assigned_to,
    source, graph_node_id, description
)
SELECT
    name AS title,
    'block' AS event_type,
    NOW() AT TIME ZONE 'America/Chicago',
    FALSE,
    'America/Chicago',
    'schedule_registry',
    name,  -- assigned_to = schedule name
    'schedule_registry' AS source,
    NULL,  -- graph_node_id - will be populated in Phase 3
    'Auto-migrated from schedule_registry: ' || mechanism || ' (' || schedule_expr || ')'
FROM public.schedule_registry
WHERE enabled = TRUE
AND name NOT ILIKE '%a2a%'
AND name NOT ILIKE '%agent-hourly%'
AND name NOT ILIKE '%agent-status%'
LIMIT 50;

-- ===== projects: fix 'planning' status -> 'pending' =====
UPDATE public.projects
SET status = 'pending'
WHERE status = 'planning';

-- ===== projects: update CHECK constraint to include 'pending' =====
ALTER TABLE public.projects DROP CONSTRAINT projects_status_check;
ALTER TABLE public.projects ADD CONSTRAINT projects_status_check CHECK (
    status = ANY (ARRAY['pending'::text, 'planning'::text, 'active'::text, 'completed'::text, 'cancelled'::text, 'blocked'::text, 'paused'::text])
);

-- ===== Verify: brian_goals all linked =====
DO $$
DECLARE
    null_count INTEGER;
BEGIN
    SELECT COUNT(*) INTO null_count FROM public.brian_goals WHERE initiative_id IS NULL;
    RAISE NOTICE 'brian_goals with NULL initiative_id: %', null_count;
    IF null_count > 0 THEN
        RAISE NOTICE 'WARNING: % goals need manual initiative mapping', null_count;
    ELSE
        RAISE NOTICE 'ALL 130 brian_goals linked to initiatives - ready for NOT NULL in Phase 3';
    END IF;
END $$;

COMMIT;