# Auto-Huddle Schema Reference

## SQLite Schema Extensions (ecosystem_central.db)

### huddle_vps — Dynamic VP Agent Roster
```sql
CREATE TABLE IF NOT EXISTS huddle_vps (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    agent TEXT UNIQUE NOT NULL,
    active BOOLEAN DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

Populated on first run with the default 9 VPs. The `get_vp_agents()` method in the interactive huddle CLI reads `WHERE active = 1 ORDER BY agent`.

**Manage VPs:**
```sql
-- Add
INSERT INTO huddle_vps (agent, active) VALUES ('new-agent', 1);
-- Soft-remove
UPDATE huddle_vps SET active = 0 WHERE agent = 'agent-name';
-- Reactivate
UPDATE huddle_vps SET active = 1 WHERE agent = 'agent-name';
-- List active
SELECT agent FROM huddle_vps WHERE active = 1 ORDER BY agent;
```

### huddle_messages — Added Columns
```sql
-- Original columns: id, session_id, agent, message, timestamp
-- Added Aug 7, 2026:
ALTER TABLE huddle_messages ADD COLUMN topic TEXT;
ALTER TABLE huddle_messages ADD COLUMN round_num INTEGER;
```

### huddle_agreements — Added Columns
```sql
-- Original columns: id, session_id, topic, agreement, timestamp
-- Added Aug 7, 2026:
ALTER TABLE huddle_agreements ADD COLUMN agreed_by TEXT DEFAULT 'all';
ALTER TABLE huddle_agreements ADD COLUMN unresolved TEXT;
```

## PostgreSQL Context Queries (ecosystem_central DB)

### Recent Agent Dreams
```sql
SELECT agent_name, dream_type, LEFT(COALESCE(summary, ''), 200)
FROM altair.agent_dreams
WHERE created_at > NOW() - INTERVAL '24 hours'
ORDER BY created_at DESC
LIMIT 20;
```
Schema: `id BIGINT`, `agent_name TEXT`, `dream_type TEXT`, `summary TEXT NOT NULL`, `details TEXT`, `metrics JSONB`, `created_at TIMESTAMPTZ`.

### Knowledge Bridge (unread)
```sql
SELECT sender, target, LEFT(COALESCE(body, ''), 200)
FROM altair.knowledge_bridge
WHERE created_at > NOW() - INTERVAL '24 hours'
AND read_at IS NULL
LIMIT 10;
```
Schema: `id BIGINT`, `sender TEXT`, `target TEXT`, `subject TEXT NOT NULL`, `body TEXT`, `urgency TEXT CHECK (IN ('routine','important','critical'))`, `created_at TIMESTAMPTZ`, `read_at TIMESTAMPTZ`.

## DeepSeek API Pattern

The script uses `urllib.request` (not `requests` library — no dependency needed) to call `https://api.deepseek.com/v1/chat/completions` with:
- Model: `deepseek-chat`
- System prompt per VP persona (role + personality + expertise)
- User prompt with ecosystem context + previous rounds + current topic
- max_tokens: 500 (VPs), 600 (Altair synthesis)
- temperature: 0.7

API key loaded from `~/.hermes/.env` → `DEEPSEEK_API_KEY`.

## Redis Delivery

Digest pushed to `altair:outbox` list via `redis-cli LPUSH`. The `altair_telegram_handler.py` cron (runs every 1m) picks it up and delivers to Brian's Telegram chat (ID 1116052367).

## Cron Entry

```
15 2 * * * export $(grep -v '^#' /home/successbrian/.hermes/.env | xargs) && /usr/bin/python3 /home/successbrian/scripts/auto_huddle.py >> /home/successbrian/logs/auto_huddle.log 2>&1
```

Fires at 2:15 AM CDT daily — right at the start of the deepnight shift window (2am-6am). Digest available in Telegram before Brian wakes up.
