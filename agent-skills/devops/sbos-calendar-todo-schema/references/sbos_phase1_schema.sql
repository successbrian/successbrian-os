-- =============================================================================
-- PHASE 1: SBOS SCHEMA CHANGES — Safe, additive, no data loss
-- Date: 2026-09-14, Agent: Altair
-- Status: EXECUTED AND VERIFIED (18:45 CDT)
-- Applied: psql -h 127.0.0.1 -U postgres -d ecosystem_central -f sbos_phase1_schema.sql
-- =============================================================================

BEGIN;

-- ---- initiatives: add new columns (all nullable) ----
ALTER TABLE public.initiatives
    ADD COLUMN IF NOT EXISTS graph_node_id INTEGER,
    ADD COLUMN IF NOT EXISTS target_date DATE,
    ADD COLUMN IF NOT EXISTS progress_pct INTEGER DEFAULT 0 CHECK (progress_pct >= 0 AND progress_pct <= 100),
    ADD COLUMN IF NOT EXISTS success_metrics JSONB DEFAULT '{}';

ALTER TABLE public.initiatives
    ADD CONSTRAINT initiatives_graph_node_fk
    FOREIGN KEY (graph_node_id) REFERENCES public.graph_nodes(id)
    ON DELETE SET NULL;

-- ---- brian_goals: ADD new columns FIRST (nullable), initiative_id stays as-is ----
-- NOTE: Do NOT ALTER COLUMN SET NOT NULL yet — must backfill initiative_id first
-- Phase 2 will make it NOT NULL after data validation
ALTER TABLE public.brian_goals
    ADD COLUMN IF NOT EXISTS initiative_id INTEGER,
    ADD COLUMN IF NOT EXISTS parent_goal_id INTEGER,
    ADD COLUMN IF NOT EXISTS graph_node_id INTEGER,
    ADD COLUMN IF NOT EXISTS start_date DATE,
    ADD COLUMN IF NOT EXISTS source VARCHAR(50) DEFAULT 'brian_manual';

ALTER TABLE public.brian_goals
    ADD CONSTRAINT brian_goals_parent_fk
    FOREIGN KEY (parent_goal_id) REFERENCES public.brian_goals(id)
    ON DELETE SET NULL;

ALTER TABLE public.brian_goals
    ADD CONSTRAINT brian_goals_graph_node_fk
    FOREIGN KEY (graph_node_id) REFERENCES public.graph_nodes(id)
    ON DELETE SET NULL;

-- NOTE: initiative_id FK added but NOT SET NOT NULL — Phase 2 backfills then constrains
ALTER TABLE public.brian_goals
    ADD CONSTRAINT brian_goals_initiative_fk
    FOREIGN KEY (initiative_id) REFERENCES public.initiatives(id)
    ON DELETE CASCADE;

-- ---- projects: add new columns ----
ALTER TABLE public.projects
    ADD COLUMN IF NOT EXISTS initiative_id INTEGER,
    ADD COLUMN IF NOT EXISTS start_date TIMESTAMP WITH TIME ZONE,
    ADD COLUMN IF NOT EXISTS target_date DATE,
    ADD COLUMN IF NOT EXISTS graph_node_id INTEGER,
    ADD COLUMN IF NOT EXISTS lead_agent TEXT;

ALTER TABLE public.projects
    ADD CONSTRAINT projects_initiative_fk
    FOREIGN KEY (initiative_id) REFERENCES public.initiatives(id)
    ON DELETE SET NULL;

ALTER TABLE public.projects
    ADD CONSTRAINT projects_graph_node_fk
    FOREIGN KEY (graph_node_id) REFERENCES public.graph_nodes(id)
    ON DELETE SET NULL;

-- ---- tasks: add new columns ----
ALTER TABLE public.tasks
    ADD COLUMN IF NOT EXISTS initiative_id INTEGER,
    ADD COLUMN IF NOT EXISTS project_id INTEGER,
    ADD COLUMN IF NOT EXISTS goal_id INTEGER,
    ADD COLUMN IF NOT EXISTS start_date TIMESTAMP WITH TIME ZONE,
    ADD COLUMN IF NOT EXISTS dependency_ids INTEGER[],
    ADD COLUMN IF NOT EXISTS graph_node_id INTEGER,
    ADD COLUMN IF NOT EXISTS owner_agent TEXT;

ALTER TABLE public.tasks
    ADD CONSTRAINT tasks_initiative_fk
    FOREIGN KEY (initiative_id) REFERENCES public.initiatives(id)
    ON DELETE SET NULL;

ALTER TABLE public.tasks
    ADD CONSTRAINT tasks_project_fk
    FOREIGN KEY (project_id) REFERENCES public.projects(id)
    ON DELETE CASCADE;

ALTER TABLE public.tasks
    ADD CONSTRAINT tasks_goal_fk
    FOREIGN KEY (goal_id) REFERENCES public.brian_goals(id)
    ON DELETE SET NULL;

ALTER TABLE public.tasks
    ADD CONSTRAINT tasks_graph_node_fk
    FOREIGN KEY (graph_node_id) REFERENCES public.graph_nodes(id)
    ON DELETE SET NULL;

-- ---- brian_todo: add new columns ----
ALTER TABLE public.brian_todo
    ADD COLUMN IF NOT EXISTS task_id INTEGER,
    ADD COLUMN IF NOT EXISTS initiative_id INTEGER,
    ADD COLUMN IF NOT EXISTS project_id INTEGER,
    ADD COLUMN IF NOT EXISTS goal_id INTEGER,
    ADD COLUMN IF NOT EXISTS start_date DATE,
    ADD COLUMN IF NOT EXISTS graph_node_id INTEGER,
    ADD COLUMN IF NOT EXISTS source_ref JSONB DEFAULT '{}',
    ADD COLUMN IF NOT EXISTS worker_type TEXT;

ALTER TABLE public.brian_todo
    ADD CONSTRAINT brian_todo_task_fk
    FOREIGN KEY (task_id) REFERENCES public.tasks(id)
    ON DELETE CASCADE;

ALTER TABLE public.brian_todo
    ADD CONSTRAINT brian_todo_initiative_fk
    FOREIGN KEY (initiative_id) REFERENCES public.initiatives(id)
    ON DELETE SET NULL;

ALTER TABLE public.brian_todo
    ADD CONSTRAINT brian_todo_project_fk
    FOREIGN KEY (project_id) REFERENCES public.projects(id)
    ON DELETE CASCADE;

ALTER TABLE public.brian_todo
    ADD CONSTRAINT brian_todo_goal_fk
    FOREIGN KEY (goal_id) REFERENCES public.brian_goals(id)
    ON DELETE CASCADE;

ALTER TABLE public.brian_todo
    ADD CONSTRAINT brian_todo_graph_node_fk
    FOREIGN KEY (graph_node_id) REFERENCES public.graph_nodes(id)
    ON DELETE SET NULL;

-- ---- calendar_events: NEW TABLE ----
CREATE TABLE IF NOT EXISTS public.calendar_events (
    id BIGSERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT,
    event_type VARCHAR(20) NOT NULL DEFAULT 'meeting' CHECK (event_type IN ('meeting','block','reminder','milestone','deadline','focus_time','personal')),
    start_time TIMESTAMP WITH TIME ZONE NOT NULL,
    end_time TIMESTAMP WITH TIME ZONE,
    all_day BOOLEAN DEFAULT FALSE,
    timezone TEXT DEFAULT 'America/Chicago',
    linked_entity_type VARCHAR(30),
    linked_entity_id INTEGER,
    linked_initiative_id INTEGER,
    linked_goal_id INTEGER,
    linked_task_id INTEGER,
    linked_todo_id INTEGER,
    assigned_to TEXT,
    created_by TEXT,
    status VARCHAR(20) DEFAULT 'scheduled' CHECK (status IN ('scheduled','completed','cancelled','rescheduled')),
    priority VARCHAR(10) DEFAULT 'medium' CHECK (priority IN ('low','medium','high','critical')),
    reminders JSONB DEFAULT '[]',
    recurrence JSONB DEFAULT '{}',
    source VARCHAR(30) DEFAULT 'manual' CHECK (source IN ('manual','schedule_registry','cron','n8n','agent','import')),
    graph_node_id INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_calendar_start ON public.calendar_events(start_time);
CREATE INDEX IF NOT EXISTS idx_calendar_assigned ON public.calendar_events(assigned_to, start_time);
CREATE INDEX IF NOT EXISTS idx_calendar_initiative ON public.calendar_events(linked_initiative_id);
CREATE INDEX IF NOT EXISTS idx_calendar_entity ON public.calendar_events(linked_entity_type, linked_entity_id);

ALTER TABLE public.calendar_events
    ADD CONSTRAINT calendar_initiative_fk
    FOREIGN KEY (linked_initiative_id) REFERENCES public.initiatives(id)
    ON DELETE SET NULL;

ALTER TABLE public.calendar_events
    ADD CONSTRAINT calendar_goal_fk
    FOREIGN KEY (linked_goal_id) REFERENCES public.brian_goals(id)
    ON DELETE SET NULL;

ALTER TABLE public.calendar_events
    ADD CONSTRAINT calendar_task_fk
    FOREIGN KEY (linked_task_id) REFERENCES public.tasks(id)
    ON DELETE CASCADE;

ALTER TABLE public.calendar_events
    ADD CONSTRAINT calendar_todo_fk
    FOREIGN KEY (linked_todo_id) REFERENCES public.brian_todo(id)
    ON DELETE CASCADE;

ALTER TABLE public.calendar_events
    ADD CONSTRAINT calendar_graph_node_fk
    FOREIGN KEY (graph_node_id) REFERENCES public.graph_nodes(id)
    ON DELETE SET NULL;

CREATE OR REPLACE FUNCTION update_calendar_events_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_calendar_events_updated ON public.calendar_events;
CREATE TRIGGER trg_calendar_events_updated
    BEFORE UPDATE ON public.calendar_events
    FOR EACH ROW EXECUTE FUNCTION outreach.update_calendar_events_timestamp();

COMMIT;