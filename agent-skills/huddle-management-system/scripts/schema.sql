-- Huddle Management System Database Schema
-- Run in ecosystem_central database

-- 1. Huddle Requests - upgrade potentials, training needs, cross-agent issues
CREATE TABLE IF NOT EXISTS public.huddle_requests (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_agent VARCHAR(100) NOT NULL,
    request_type VARCHAR(50) NOT NULL, -- 'upgrade_potential', 'training_need', 'cross_agent_issue', 'ecosystem_service_proposal', 'ceo_decision_needed'
    title VARCHAR(300) NOT NULL,
    description TEXT,
    priority VARCHAR(20) DEFAULT 'normal', -- 'critical', 'high', 'normal', 'low'
    status VARCHAR(30) DEFAULT 'pending', -- 'pending', 'assigned_to_huddle', 'in_progress', 'completed', 'deferred', 'cancelled'
    target_vps TEXT[], -- which VPs this involves
    related_systems TEXT[], -- e.g., ['trafficstreemz', 'dealsdesk', 'enrichment']
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    assigned_huddle_id UUID,
    resolved_at TIMESTAMP WITH TIME ZONE,
    resolution_notes TEXT
);

CREATE INDEX IF NOT EXISTS idx_huddle_requests_source ON public.huddle_requests(source_agent);
CREATE INDEX IF NOT EXISTS idx_huddle_requests_status ON public.huddle_requests(status);
CREATE INDEX IF NOT EXISTS idx_huddle_requests_priority ON public.huddle_requests(priority);
CREATE INDEX IF NOT EXISTS idx_huddle_requests_target_vps ON public.huddle_requests USING GIN(target_vps);

-- 2. VP Huddle Minimums - minimum weekly huddles per VP level agent
CREATE TABLE IF NOT EXISTS public.vp_huddle_minimums (
    id SERIAL PRIMARY KEY,
    vp_agent VARCHAR(100) UNIQUE NOT NULL,
    min_huddles_per_week INTEGER DEFAULT 1,
    min_huddles_per_day NUMERIC(3,2) DEFAULT 0, -- e.g., 0.5 = every 2 days
    requires_ceo_presence BOOLEAN DEFAULT FALSE, -- Meghan = true
    ceo_decision_trigger BOOLEAN DEFAULT TRUE, -- auto-huddle when CEO decision needed
    last_huddle_at TIMESTAMP WITH TIME ZONE,
    huddles_this_week INTEGER DEFAULT 0,
    week_start_date DATE DEFAULT CURRENT_DATE,
    active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Initialize VP minimums
INSERT INTO public.vp_huddle_minimums (vp_agent, min_huddles_per_week, min_huddles_per_day, requires_ceo_presence, ceo_decision_trigger) VALUES
    ('meghan-alpha', 2, 0.5, TRUE, TRUE),
    ('dealsdesk', 1, 0.25, FALSE, TRUE),
    ('oliabo-lead', 1, 0.25, FALSE, TRUE),
    ('trafficstreemz', 1, 0.25, FALSE, TRUE),
    ('vera', 1, 0.25, FALSE, TRUE),
    ('real-estate-intel', 1, 0.25, FALSE, TRUE),
    ('lyra', 1, 0.25, FALSE, TRUE)
ON CONFLICT (vp_agent) DO UPDATE SET
    min_huddles_per_week = EXCLUDED.min_huddles_per_week,
    min_huddles_per_day = EXCLUDED.min_huddles_per_day,
    requires_ceo_presence = EXCLUDED.requires_ceo_presence,
    ceo_decision_trigger = EXCLUDED.ceo_decision_trigger,
    updated_at = NOW();

-- 3. Huddle Schedule - planned and completed huddles
CREATE TABLE IF NOT EXISTS public.huddle_schedule (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    left_agent VARCHAR(100) NOT NULL DEFAULT 'altair',
    right_agent VARCHAR(100) NOT NULL,
    scheduled_for TIMESTAMP WITH TIME ZONE NOT NULL,
    status VARCHAR(30) DEFAULT 'scheduled', -- 'scheduled', 'in_progress', 'completed', 'cancelled', 'rescheduled'
    trigger_reason VARCHAR(50), -- 'minimum_cadence', 'request_driven', 'ceo_decision', 'training_need', 'followup', 'cross_agent_sync'
    trigger_request_ids UUID[], -- huddle_requests that triggered this
    session_id UUID, -- links to huddle_sessions when completed
    agenda_generated BOOLEAN DEFAULT FALSE,
    agenda JSONB, -- structured agenda with items from both sides
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_huddle_schedule_right ON public.huddle_schedule(right_agent);
CREATE INDEX IF NOT EXISTS idx_huddle_schedule_status ON public.huddle_schedule(status);
CREATE INDEX IF NOT EXISTS idx_huddle_schedule_scheduled ON public.huddle_schedule(scheduled_for);

-- 4. Huddle Agenda Items - detailed agenda from both sides
CREATE TABLE IF NOT EXISTS public.huddle_agenda_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    huddle_schedule_id UUID NOT NULL REFERENCES public.huddle_schedule(id) ON DELETE CASCADE,
    source_agent VARCHAR(100) NOT NULL, -- which agent proposed this
    item_type VARCHAR(50) NOT NULL, -- 'update', 'decision_needed', 'training', 'sync', 'blocker', 'service_proposal'
    title VARCHAR(300) NOT NULL,
    description TEXT,
    priority VARCHAR(20) DEFAULT 'normal',
    status VARCHAR(30) DEFAULT 'pending', -- 'pending', 'discussing', 'decided', 'deferred', 'action_item_created'
    round_target INTEGER, -- which round to discuss (1, 2, 3, etc.)
    decision_outcome TEXT,
    action_items_created UUID[], -- links to huddle_tasks
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_huddle_agenda_schedule ON public.huddle_agenda_items(huddle_schedule_id);
CREATE INDEX IF NOT EXISTS idx_huddle_agenda_source ON public.huddle_agenda_items(source_agent);

-- 5. Ecosystem Services - services created from multi-agent requests
CREATE TABLE IF NOT EXISTS public.ecosystem_services (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    source_request_ids UUID[], -- huddle_requests that led to this service
    owner_agent VARCHAR(100) NOT NULL, -- who runs it
    consumers TEXT[], -- which agents use it
    status VARCHAR(30) DEFAULT 'proposed', -- 'proposed', 'approved', 'building', 'active', 'deprecated'
    api_endpoint VARCHAR(300),
    config JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    activated_at TIMESTAMP WITH TIME ZONE,
    created_by VARCHAR(100) NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_ecosystem_services_owner ON public.ecosystem_services(owner_agent);
CREATE INDEX IF NOT EXISTS idx_ecosystem_services_status ON public.ecosystem_services(status);

-- 6. VP Training Tracker - what training each VP needs
CREATE TABLE IF NOT EXISTS public.vp_training_needs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    vp_agent VARCHAR(100) NOT NULL,
    training_topic VARCHAR(300) NOT NULL,
    description TEXT,
    priority VARCHAR(20) DEFAULT 'normal',
    status VARCHAR(30) DEFAULT 'identified', -- 'identified', 'scheduled_in_huddle', 'in_progress', 'completed', 'deferred'
    source VARCHAR(50), -- 'huddle', 'knowledge_bridge', 'dream', 'direct_observation', 'meghan_directive'
    source_id UUID, -- link to huddle_request, huddle_schedule, etc.
    assigned_huddle_id UUID REFERENCES public.huddle_schedule(id),
    completed_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_vp_training_vp ON public.vp_training_needs(vp_agent);
CREATE INDEX IF NOT EXISTS idx_vp_training_status ON public.vp_training_needs(status);

-- 7. Huddle Followup Tracker - tracks followup huddles needed
CREATE TABLE IF NOT EXISTS public.huddle_followups (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_huddle_id UUID NOT NULL REFERENCES public.huddle_schedule(id),
    followup_with_agent VARCHAR(100) NOT NULL,
    reason TEXT NOT NULL,
    keywords_matched TEXT[],
    priority VARCHAR(20) DEFAULT 'normal',
    status VARCHAR(30) DEFAULT 'pending', -- 'pending', 'scheduled', 'completed', 'cancelled'
    scheduled_huddle_id UUID REFERENCES public.huddle_schedule(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    resolved_at TIMESTAMP WITH TIME ZONE
);

CREATE INDEX IF NOT EXISTS idx_huddle_followups_source ON public.huddle_followups(source_huddle_id);
CREATE INDEX IF NOT EXISTS idx_huddle_followups_status ON public.huddle_followups(status);