# Huddle Database Schema

All tables in `ecosystem_central.public`.

## huddle_vps — VP Registry

```sql
CREATE TABLE public.huddle_vps (
    agent TEXT PRIMARY KEY,
    domain TEXT NOT NULL,
    display_name TEXT,
    active BOOLEAN DEFAULT true,
    added_at TIMESTAMPTZ DEFAULT NOW()
);

-- Current VPs (Aug 2026):
INSERT INTO huddle_vps (agent, domain, display_name) VALUES
    ('dealsdesk', 'Hardware Deals & Pricing', 'DealsDesk'),
    ('oliabo-lead', 'Oliabo Health/MLM', 'Oliabo Lead'),
    ('onetrade', 'Crypto MLM & Arbitrage', 'OneTrade'),
    ('gotbackup', 'Got Backup/Cloud Storage', 'Got Backup'),
    ('real-estate-lead', 'Real Estate Tax Liens', 'Real Estate Intel'),
    ('enrichment-specialist', 'Lead Enrichment & Social Mapping', 'Enrichment'),
    ('monetization-specialist', 'Revenue & Monetization', 'Monetization');
```

## huddle_sessions

```sql
CREATE TABLE public.huddle_sessions (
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
```

## huddle_messages

```sql
CREATE TABLE public.huddle_messages (
    id SERIAL PRIMARY KEY,
    session_id UUID REFERENCES public.huddle_sessions(id) ON DELETE CASCADE,
    topic TEXT,
    round_num INTEGER NOT NULL DEFAULT 0,
    agent TEXT NOT NULL,
    content TEXT NOT NULL,
    response_time_ms INTEGER,
    spoken_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

## huddle_agreements

```sql
CREATE TABLE public.huddle_agreements (
    id SERIAL PRIMARY KEY,
    session_id UUID REFERENCES public.huddle_sessions(id) ON DELETE CASCADE,
    topic TEXT NOT NULL,
    agreement TEXT,
    unresolved TEXT,
    agreed_by TEXT[] NOT NULL,
    decided_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

## huddle_tasks

```sql
CREATE TABLE public.huddle_tasks (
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
```

## huddle_reviews

```sql
CREATE TABLE public.huddle_reviews (
    id SERIAL PRIMARY KEY,
    session_id UUID REFERENCES public.huddle_sessions(id) ON DELETE CASCADE,
    reviewer TEXT NOT NULL,
    findings TEXT,
    changes_needed BOOLEAN DEFAULT FALSE,
    changes_detail TEXT,
    reviewed_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

## huddle_notifications

```sql
CREATE TABLE public.huddle_notifications (
    id SERIAL PRIMARY KEY,
    session_id UUID REFERENCES public.huddle_sessions(id) ON DELETE CASCADE,
    agent TEXT NOT NULL,
    decision_summary TEXT NOT NULL,
    notified_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    ack_at TIMESTAMPTZ
);
```

## Useful Queries

```sql
-- View last 3 huddles with a specific VP
SELECT started_at, summary, status, topics_count, rounds_total 
FROM huddle_sessions 
WHERE right_agent = 'dealsdesk' 
ORDER BY started_at DESC LIMIT 3;

-- Get full transcript of a session
SELECT round_num, topic, agent, content 
FROM huddle_messages 
WHERE session_id = '...' 
ORDER BY spoken_at;

-- Get unresolved agreements across all huddles
SELECT s.right_agent, a.topic, a.unresolved, a.decided_at
FROM huddle_agreements a
JOIN huddle_sessions s ON a.session_id = s.id
WHERE a.unresolved IS NOT NULL AND a.unresolved != ''
ORDER BY a.decided_at DESC;

-- Find stalled sessions (>30 min active)
SELECT id, right_agent, started_at 
FROM huddle_sessions 
WHERE status = 'active' AND started_at < NOW() - INTERVAL '30 minutes';
```
