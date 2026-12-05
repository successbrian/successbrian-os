# successbrian_os Schema Reference

**Created:** Jul 23, 2026 after Gemini Collab validation
**Location:** PostgreSQL on K11-Alpha, database `ecosystem_central`, schema `successbrian_os`
**Access:** User `successbrian` via local socket, user `gamma_fleet` via tunnel

## Core Tables

### outbox — Universal Message Bus

All fleet communication. Every agent reads and writes here every heartbeat.

```sql
CREATE TABLE successbrian_os.outbox (
    id BIGSERIAL PRIMARY KEY,
    source_agent TEXT NOT NULL,       -- 'altair', 'meghan-alpha', 'lyra', etc.
    message_type TEXT NOT NULL DEFAULT 'broadcast',  -- 'broadcast', 'directive', 'logbeagle_analysis', 'knowledge', 'protocol'
    target_agent TEXT,                -- NULL = all, or specific agent name
    subject TEXT NOT NULL,
    body TEXT NOT NULL,
    priority TEXT DEFAULT 'normal',   -- 'low', 'normal', 'high', 'critical'
    delivered_at TIMESTAMPTZ,         -- NULL = not yet consumed
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

**Gemini-identified fix needed (Round 4):** Add:
- `idempotency_key TEXT UNIQUE` — prevent duplicate actions on worker restart
- `state TEXT DEFAULT 'pending'` — lifecycle tracking (pending→processing→completed→failed)
- `error TEXT` — error details on failure

**Indexes:** `idx_outbox_created (created_at)`, `idx_outbox_delivered (delivered_at)`

### tasks — Task Queue

The Telegram Router (kernel) writes assignments here. Agents check at startup and mark done.

```sql
CREATE TABLE successbrian_os.tasks (
    id BIGSERIAL PRIMARY KEY,
    assigned_to TEXT NOT NULL,
    assigned_by TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    priority TEXT DEFAULT 'normal',
    status TEXT DEFAULT 'pending',     -- 'pending', 'in_progress', 'done', 'blocked'
    source_outbox_id BIGINT REFERENCES successbrian_os.outbox(id),
    completed_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

**Indexes:** `idx_tasks_assigned_to (assigned_to)`, `idx_tasks_status (status)`

### logs — Centralized Logging

All agents and scripts write here instead of random files. Logbeagle reads from here.

```sql
CREATE TABLE successbrian_os.logs (
    id BIGSERIAL PRIMARY KEY,
    source_agent TEXT NOT NULL,
    log_level TEXT NOT NULL DEFAULT 'info',  -- 'debug', 'info', 'warn', 'error', 'critical'
    component TEXT NOT NULL,
    message TEXT NOT NULL,
    details JSONB,
    hostname TEXT DEFAULT 'k11-alpha',
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

**Helper functions:**
```sql
-- Write a log entry
SELECT successbrian_os.write_log('source', 'level', 'component', 'message', '{"details": "json"}');

-- Get recent errors for a component
SELECT * FROM successbrian_os.get_recent_errors('component_name', 60);
```

### market_data / signals / orders — Trading System

See `/home/financial_system/` and `/home/agents/workspace/blueprints/trading-agent-system.md`.

## Logs vs Outbox Distinction (CRITICAL — established Jul 22)

| Write to logs | Write to outbox |
|---|---|
| Pipeline ran, errors, throughput | What I learned, what worked/didn't |
| "It's all green" status | Discoveries, patterns, fleet knowledge |
| Operational data | Strategic knowledge |
| Logbeagle reads this | All agents read this every heartbeat |

## Permissions

```sql
-- successbrian has full access (local socket)
-- gamma_fleet has read/write (via tunnel)
GRANT USAGE ON SCHEMA successbrian_os TO gamma_fleet;
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA successbrian_os TO gamma_fleet;
GRANT USAGE ON ALL SEQUENCES IN SCHEMA successbrian_os TO gamma_fleet;
```

## Partitioning Strategy (Gemini recommendation)

Once volume exceeds ~50K rows, partition outbox and logs by day/week:

```sql
-- Example: range partition by creation date
CREATE TABLE successbrian_os.outbox (
    LIKE successbrian_os.outbox INCLUDING DEFAULTS
) PARTITION BY RANGE (created_at);

CREATE TABLE successbrian_os.outbox_2026_07 PARTITION OF successbrian_os.outbox
    FOR VALUES FROM ('2026-07-01') TO ('2026-08-01');
```

Automated retention cron drops partitions older than 90 days.
