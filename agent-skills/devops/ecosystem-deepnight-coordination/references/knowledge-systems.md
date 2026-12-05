# Knowledge Bridge + Question Engine Schemas

## Knowledge Bridge — Agent-to-Agent Learning
```sql
CREATE TABLE altair.knowledge_bridge (
    id SERIAL PRIMARY KEY,
    from_agent TEXT NOT NULL,         -- altair, dealsdesk
    to_agent TEXT NOT NULL,
    category TEXT,                    -- hardware, pricing, grading, process
    title TEXT NOT NULL,
    detail TEXT,
    actionable BOOLEAN DEFAULT FALSE,
    status TEXT DEFAULT 'unread',     -- unread, read, acknowledged, actioned
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

**DealsDesk inbox view:**
```sql
CREATE VIEW altair.dealsdesk_inbox AS
SELECT * FROM altair.knowledge_bridge
WHERE to_agent = 'dealsdesk' AND status = 'unread'
ORDER BY actionable DESC, created_at DESC;
```

## Question Engine — Continuous Knowledge Gap Filling
```sql
CREATE TABLE altair.question_engine (
    id SERIAL PRIMARY KEY,
    question TEXT NOT NULL,
    target TEXT NOT NULL,              -- brian, gemini, grok, kimi, minimax, chatgpt, deepseek
    category TEXT,                      -- hardware, pricing, strategy, architecture, mlm
    priority TEXT DEFAULT 'medium',
    status TEXT DEFAULT 'pending',      -- pending, asked, answered, resolved
    answer TEXT,
    answer_source TEXT,
    answer_confidence TEXT,
    asked_by TEXT DEFAULT 'altair',
    context TEXT,                       -- why we need to know this
    follow_up TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

**Key views:**
- `altair.open_questions` — all pending, sorted by priority + age
- `altair.brians_questions` — Brian's queue for Idemia hours
