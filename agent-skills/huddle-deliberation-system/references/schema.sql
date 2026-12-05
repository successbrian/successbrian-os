-- Huddle Deliberation System — Database Schema
-- Run against: ecosystem_central (localhost, user: successbrian)

-- Sessions: one per huddle
CREATE TABLE IF NOT EXISTS public.huddle_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    ended_at TIMESTAMPTZ,
    left_agent TEXT NOT NULL DEFAULT 'altair',
    right_agent TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'active'
        CHECK (status IN ('active','completed','review_pending','reviewed','decisions_finalized')),
    summary TEXT,
    topics_count INTEGER DEFAULT 0,
    rounds_total INTEGER DEFAULT 0
);

-- Every agent message in the deliberation
CREATE TABLE IF NOT EXISTS public.huddle_messages (
    id SERIAL PRIMARY KEY,
    session_id UUID REFERENCES public.huddle_sessions(id) ON DELETE CASCADE,
    topic TEXT,
    round_num INTEGER NOT NULL DEFAULT 0,
    agent TEXT NOT NULL,
    content TEXT NOT NULL,
    response_time_ms INTEGER,
    spoken_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Agreements reached per topic (from round 3)
CREATE TABLE IF NOT EXISTS public.huddle_agreements (
    id SERIAL PRIMARY KEY,
    session_id UUID REFERENCES public.huddle_sessions(id) ON DELETE CASCADE,
    topic TEXT NOT NULL,
    agreement TEXT,
    unresolved TEXT,
    agreed_by TEXT[] NOT NULL,
    decided_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Tasks extracted and assigned
CREATE TABLE IF NOT EXISTS public.huddle_tasks (
    id SERIAL PRIMARY KEY,
    session_id UUID REFERENCES public.huddle_sessions(id) ON DELETE CASCADE,
    agent TEXT NOT NULL,
    task TEXT NOT NULL,
    source_topic TEXT,
    sbos_goal_id TEXT,
    status TEXT DEFAULT 'pending'
        CHECK (status IN ('pending','in_progress','done','deferred')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Post-huddle review by Meghan/Lyra/Mavity
CREATE TABLE IF NOT EXISTS public.huddle_reviews (
    id SERIAL PRIMARY KEY,
    session_id UUID REFERENCES public.huddle_sessions(id) ON DELETE CASCADE,
    reviewer TEXT NOT NULL,
    findings TEXT,
    changes_needed BOOLEAN DEFAULT FALSE,
    changes_detail TEXT,
    reviewed_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Notifications sent to affected agents
CREATE TABLE IF NOT EXISTS public.huddle_notifications (
    id SERIAL PRIMARY KEY,
    session_id UUID REFERENCES public.huddle_sessions(id) ON DELETE CASCADE,
    agent TEXT NOT NULL,
    decision_summary TEXT NOT NULL,
    notified_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    ack_at TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_huddle_sessions_status ON public.huddle_sessions(status);
CREATE INDEX IF NOT EXISTS idx_huddle_messages_session ON public.huddle_messages(session_id);
CREATE INDEX IF NOT EXISTS idx_huddle_reviews_session ON public.huddle_reviews(session_id);
CREATE INDEX IF NOT EXISTS idx_huddle_tasks_status ON public.huddle_tasks(status);

-- Query examples:
-- Previous context: SELECT * FROM huddle_sessions WHERE left_agent='altair' AND right_agent='dealsdesk' ORDER BY started_at DESC LIMIT 3
-- Full transcript: SELECT * FROM huddle_messages WHERE session_id='...' ORDER BY spoken_at
-- Unresolved: SELECT a.* FROM huddle_agreements a JOIN huddle_sessions s ON a.session_id=s.id WHERE s.left_agent='altair' AND s.right_agent='dealsdesk' AND a.unresolved IS NOT NULL AND a.unresolved != ''
-- Stalled: SELECT * FROM huddle_sessions WHERE status='active' AND started_at < NOW() - INTERVAL '30 minutes'
