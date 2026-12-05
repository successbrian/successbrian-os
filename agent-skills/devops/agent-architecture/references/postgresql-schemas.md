# PostgreSQL Table Schemas — Operational Data

## Dreams (altair.agent_dreams)
```sql
CREATE TABLE altair.agent_dreams (
    id SERIAL PRIMARY KEY,
    agent_name TEXT NOT NULL,          -- altair, meghan, oliabo-lead, dealsdesk, gotbackup-lead
    dream_at TIMESTAMPTZ DEFAULT NOW(),
    category TEXT,                      -- review, introspection, money, dev, self_improvement, night_briefing, coordination
    summary TEXT,
    key_findings TEXT[],                -- bullet points as array
    dev_tasks_created INT DEFAULT 0,
    skills_patched INT DEFAULT 0,
    memories_updated INT DEFAULT 0,
    mood TEXT,                          -- optimistic, concerned, focused, curious, determined
    next_dream_focus TEXT
);
```

## System Logs (altair.system_logs)
```sql
CREATE TABLE altair.system_logs (
    id SERIAL PRIMARY KEY,
    source TEXT NOT NULL,               -- lyra_watchdog, ecosystem_health, deal_alerter
    level TEXT DEFAULT 'INFO',          -- INFO, WARN, ERROR, DEBUG
    message TEXT,
    details JSONB,
    logged_at TIMESTAMPTZ DEFAULT NOW()
);
```

## Dev Tasks (altair.dev_tasks)
```sql
CREATE TABLE altair.dev_tasks (
    id SERIAL PRIMARY KEY,
    created_by TEXT NOT NULL,           -- altair, meghan
    assigned_to TEXT,                   -- altair, meghan, oliabo-lead, dealsdesk
    priority TEXT DEFAULT 'medium',     -- critical, high, medium, low
    category TEXT,                      -- grading_engine, new_agent, revenue, prospecting, content, infrastructure
    title TEXT NOT NULL,
    description TEXT,
    suggested_fix TEXT,
    status TEXT DEFAULT 'pending',      -- pending, in_progress, completed, blocked
    needs_brian BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    completed_at TIMESTAMPTZ
);
```

## Research Insights (altair.research_insights)
```sql
CREATE TABLE altair.research_insights (
    id SERIAL PRIMARY KEY,
    category TEXT,                      -- hardware, models, power, database, scraping, training, etc.
    question TEXT,
    key_findings TEXT[],
    actionable BOOLEAN DEFAULT TRUE,
    impact TEXT,                        -- HIGH, MEDIUM, LOW
    recorded_at TIMESTAMPTZ DEFAULT NOW()
);
```

## Hardware Prices (altair.hardware_price_history)
```sql
CREATE TABLE altair.hardware_price_history (
    id SERIAL PRIMARY KEY,
    target_id INT REFERENCES altair.hardware_targets(id),
    price NUMERIC(10,2),
    vendor TEXT,                        -- amazon, ebay, newegg, microcenter
    in_stock BOOLEAN DEFAULT TRUE,
    on_sale BOOLEAN DEFAULT FALSE,
    verified BOOLEAN DEFAULT FALSE,     -- Brian confirmed the price
    checked_at TIMESTAMPTZ DEFAULT NOW()
);
```

## Weekly Goals (altair.weekly_goals)
```sql
CREATE TABLE altair.weekly_goals (
    id SERIAL PRIMARY KEY,
    week_start DATE DEFAULT DATE_TRUNC('week', CURRENT_DATE),
    agent TEXT,
    goal TEXT,
    metric TEXT,
    target TEXT,
    status TEXT DEFAULT 'active',
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

## System Audit (altair.system_audit)
```sql
CREATE TABLE altair.system_audit (
    id SERIAL PRIMARY KEY,
    pillar TEXT,                        -- reliability, scalability, governance, hitl
    question TEXT,
    status TEXT,                        -- solid, partial, gap, not_applicable
    current_state TEXT,
    gap_description TEXT,
    priority TEXT,                      -- critical, high, medium, low
    build_plan TEXT,
    audited_at TIMESTAMPTZ DEFAULT NOW()
);
```

## Agent Daily Status (altair.agent_daily_status)
```sql
CREATE TABLE altair.agent_daily_status (
    id SERIAL PRIMARY KEY,
    agent_name TEXT NOT NULL,
    report_date DATE DEFAULT CURRENT_DATE,
    status TEXT,                        -- healthy, degraded, down, idle
    tasks_completed INT DEFAULT 0,
    tasks_failed INT DEFAULT 0,
    summary TEXT,
    issues TEXT,
    needs_brian BOOLEAN DEFAULT FALSE,
    UNIQUE(report_date, agent_name)
);
```
