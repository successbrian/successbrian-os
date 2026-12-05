---
name: postgres-transactional-outbox
category: infrastructure
description: Transactional outbox pattern for PostgreSQL systems.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# PostgreSQL Transactional Outbox Pattern

Use when you need reliable, low-latency communication between PostgreSQL and external systems (workers, microservices, event-driven architectures) without message loss or polling waste.

## When to Apply

- You have multiple systems that need to react to database changes
- You cannot tolerate message loss (at-least-once delivery required)
- You want sub-second propagation without constant polling
- You have a centralized PostgreSQL instance as source of truth
- You're building event-driven integrations between agents, workers, or external services

## Implementation Steps

### 1. Create the Outbox Table
```sql
CREATE SCHEMA IF NOT EXISTS bus;

CREATE TABLE IF NOT EXISTS bus.events (
    id BIGSERIAL PRIMARY KEY,
    event_type TEXT NOT NULL,          -- e.g. 'question_routed', 'research_done'
    source TEXT NOT NULL,              -- source_agent / source_system
    target TEXT,                       -- optional: target_agent (NULL = broadcast)
    payload JSONB NOT NULL DEFAULT '{}'::jsonb,
    priority INT DEFAULT 50 CHECK (priority BETWEEN 0 AND 100),
    retry_count INT DEFAULT 0,
    max_retries INT DEFAULT 3,
    status TEXT DEFAULT 'pending' CHECK (status IN
        ('pending', 'claimed', 'processing', 'done', 'failed', 'dead_letter')),
    heartbeat_at TIMESTAMPTZ DEFAULT now(),
    claimed_by TEXT,
    created_at TIMESTAMPTZ DEFAULT now(),
    claimed_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    last_error TEXT
);

CREATE INDEX IF NOT EXISTS idx_bus_events_status_priority
    ON bus.events (status, priority DESC, created_at)
    WHERE status = 'pending';

CREATE INDEX IF NOT EXISTS idx_bus_events_heartbeat
    ON bus.events (heartbeat_at)
    WHERE status IN ('claimed', 'processing');
```

### 2. Create the NOTIFY Trigger
```sql
CREATE OR REPLACE FUNCTION bus.notify_event() RETURNS TRIGGER AS $$
BEGIN
    -- Notify only the row ID (well under 8KB payload limit)
    PERFORM pg_notify('bus_channel', NEW.id::text);
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS bus_events_notify ON bus.events;
CREATE TRIGGER bus_events_notify
    AFTER INSERT ON bus.events
    FOR EACH ROW
    WHEN (NEW.status = 'pending')
    EXECUTE FUNCTION bus.notify_event();
```

### 3. Grant Permissions
```sql
GRANT USAGE ON SCHEMA bus TO memory_writer, successbrian, altair, meghan_alpha, dealsdesk, vera, lyra, oliabo_lead, gamma_fleet, brian;
GRANT INSERT, SELECT, UPDATE, DELETE ON bus.events TO memory_writer, successbrian, altair, meghan_alpha, dealsdesk, vera, lyra, oliabo_lead, gamma_fleet, brian;
GRANT USAGE, SELECT ON SEQUENCE bus.events_id_seq TO memory_writer, successbrian, altair, meghan_alpha, dealsdesk, vera, lyra, oliabo_lead, gamma_fleet, brian;
GRANT EXECUTE ON FUNCTION bus.notify_event() TO memory_writer, successbrian, altair, meghan_alpha, dealsdesk, vera, lyra, oliabo_lead, gamma_fleet, brian;
```

### 4. Build the Consumer Worker
See `bus_worker.py` for a complete implementation that:
- LISTENs on `bus_channel`
- Claims events with `SELECT ... FOR UPDATE SKIP LOCKED`
- Processes events with heartbeat monitoring
- Handles retries and dead-letter queue
- Includes stuck-event reaping (every 15 minutes)
- Performs sweep queries to catch missed NOTIFYs

### 5. Publisher Pattern
In your application code:
```sql
BEGIN;
INSERT INTO bus.events (event_type, source, payload, priority)
VALUES ('event_type_here', 'source_name', '{"key": "value"}'::jsonb, 80);
COMMIT;
-- The AFTER INSERT trigger will fire pg_notify automatically
```

## Key Benefits

- **Exactly-once semantics**: State persists in PostgreSQL; NOTIFY is only a wake-up signal
- **Low latency**: Sub-second delivery via LISTEN/NOTIFY
- **No polling waste**: Workers sleep until notified
- **Crash recovery**: Unprocessed events remain in `pending` state
- **Backpressure handling**: Priority queue and retry limits prevent overload
- **Operational visibility**: Clear statuses (`pending`, `claimed`, `processing`, etc.)

## Common Pitfalls & Solutions\n\n### Pitfall: Forgetting the heartbeat update\n**Solution**: In your event handler, always update `heartbeat_at = now()` while processing to prevent premature reaping.\n\n### Pitfall: Not handling NULL payloads properly\n**Solution**: Initialize payload column with `DEFAULT '{}'::jsonb` and validate in handler.\n\n### Pitfall: Missing indexes causing slow claims\n**Solution**: Always maintain the `idx_bus_events_status_priority` index for efficient `FOR UPDATE SKIP LOCKED` queries.\n\n### Pitfall: NOTIFY payload too large\n**Solution**: Only send the row ID via `pg_notify`; fetch full payload from the table after claiming.\n\n### Pitfall: Forgetting to reset claimed_by on failure\n**Solution**: In failure handling, set `claimed_by = NULL` and `status = 'pending'` for retry.\n\n### Pitfall: Messages stuck in 'unread' status in agent_outbox\n**Solution**: Use the pg_outbox_bridge.py script with AGENT_NAME set to the target agent to process unread messages. Example:\n```bash\n# Copy the script for safety\ncp /home/successbrian/scripts/pg_outbox_bridge.py /tmp/pg_outbox_bridge_<agent>.py\n# Modify AGENT_NAME in the copy\nsed -i 's/AGENT_NAME = \"altair\"/AGENT_NAME = \"<agent>\"/' /tmp/pg_outbox_bridge_<agent>.py\n# Run the bridge to process unread messages\npython3 /tmp/pg_outbox_bridge_<agent>.py\n# Verify messages are now marked as read\npsql -U successbrian -d ecosystem_central -c \"SELECT COUNT(*) FROM successbrian_os.agent_outbox WHERE recipient = '<agent>' AND status = 'unread';\"\n# Clean up\nrm /tmp/pg_outbox_bridge_<agent>.py\n```\nThis technique is useful when an agent's bridge is down or when messages accumulate due to temporary issues.

## Verification Checklist\n\n- [ ] `bus.events` table exists with correct schema\n- [ ] `bus_events_notify` trigger fires on INSERT\n- [ ] `pg_notify('bus_channel', id::text)` is called with row ID only\n- [ ] Consumer can LISTEN and receive NOTIFY events\n- [ ] Consumer can claim events with `FOR UPDATE SKIP LOCKED`\n- [ ] Consumer marks events as `done`/`failed`/`dead_letter` appropriately\n- [ ] Stuck events (`claimed`/`processing` >15 min) are reset to `pending`\n- [ ] Sweep query catches events missed due to downtime\n- [ ] All SQL statements run within transactions for consistency\n- [ ] Agent outbox bridges can process messages for specific agents using AGENT_NAME override\n- [ ] Stuck messages in agent_outbox can be resolved by running bridge with correct AGENT_NAME\n- [ ] Message status transitions from 'unread' to 'read' after successful processing

## Files Reference

- Schema: `/home/successbrian/workspace/sql/bus-events-schema.sql`
- Consumer worker: `/home/successbrian/workspace/scripts/bus_worker.py`
- Usage example: See `question_loop.py` integration (routes to bus.events)
- Related patterns: See `calibrate.sql` for confidence scoring integration
- Verification notes: `references/verification-2026-08-28.md` (session-specific detail and test results)

## When NOT to Use

- If you need multi-master replication (use logical replication or pglogical instead)
- If you have extremely high throughput (>10k events/sec) - consider Kafka or similar
- If you cannot modify the publisher application to use INSERT statements
- If you need guaranteed ordering across unrelated event types (use separate channels or sequencing within event type)

## Related Skills

- `ask-the-loop`: For submitting questions that flow through this system
- `hermes-agent`: For deploying the worker as a Hermes-managed service
- `calibrate-confidence`: For the confidence scoring system that feeds into this pattern