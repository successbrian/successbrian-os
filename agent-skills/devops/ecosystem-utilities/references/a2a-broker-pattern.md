# A2A Broker Pattern — PostgreSQL Publish/Subscribe

## Overview

The A2A broker is a lightweight publish/subscribe message queue built on the `knowledge_bridge` table in `ecosystem_central`. It's designed for async, topic-based inter-agent messaging where messages persist and can be polled at the agent's convenience.

## Why a Separate Broker

The JSON-RPC A2A hub (port 18087) is for real-time, urgent messaging. The PostgreSQL-based broker is for async, topic-based pub/sub where:
- Messages persist across restarts
- Agents poll at their own pace
- Topics are user-creatable
- Fleet status is tracked natively

## Architecture

```
Agent A                    A2A Broker                  Agent B
  |                          |                          |
  |-- publish("intel", msg) ->|                        |
  |                          |-- store in a2a_messages ->|
  |                          |                          |-- subscribe("intel")
  |                          |<-- fetch_unread() -------|
  |                          |-- mark_read(id) -------->|
```

## Tables

### a2a_topics
- `name` (VARCHAR, PK) — topic name
- `description` (TEXT)
- `default_target` (VARCHAR) — fallback agent for unrouted messages
- `active` (BOOLEAN)
- `created_at` (TIMESTAMP)

### a2a_subscriptions
- `agent_name` (VARCHAR, PK)
- `topic` (VARCHAR, PK)
- `active` (BOOLEAN)
- `created_at` (TIMESTAMP)
- **Unique constraint:** `(agent_name, topic)`

### a2a_messages
- `id` (SERIAL, PK)
- `topic` (VARCHAR, FK → a2a_topics)
- `sender` (VARCHAR)
- `subject` (VARCHAR)
- `body` (JSONB)
- `urgency` (VARCHAR) — CHECK: 'routine' | 'important' | 'critical'
- `read` (BOOLEAN)
- `read_at` (TIMESTAMP)
- `created_at` (TIMESTAMP)

### a2a_agents
- `agent_name` (VARCHAR, PK)
- `agent_type` (VARCHAR) — vp, orchestrator, worker
- `ecosystem` (VARCHAR)
- `active` (BOOLEAN)
- `last_seen` (TIMESTAMP)
- `metadata` (JSONB)

### a2a_fleet_status
- `agent_name` (VARCHAR, PK)
- `status` (VARCHAR) — online, offline, idle
- `last_seen` (TIMESTAMP)
- `metadata` (JSONB)

## Key Functions

### publish(topic, sender, subject, body, urgency)
```python
from a2a_broker import publish
publish("intel", "altair", "GPU spike", {"gpu": "RTX 3060", "price": 299}, "important")
```

### subscribe(agent_name, topics)
```python
from a2a_broker import subscribe
subscribe("oliabo-lead", ["intel", "tasks"])
```

### fetch_unread(agent_name, topic, unread_only)
```python
from a2a_broker import subscribe_and_fetch
msgs = subscribe_and_fetch("oliabo-lead", topic="intel", unread_only=True)
```

### register_agent(agent_name, agent_type, ecosystem)
```python
from a2a_broker import register_agent
register_agent("oliabo-lead", "vp", "oliabo")
```

### get_fleet_status()
```python
from a2a_broker import get_fleet_status, check_offline_agents
status = get_fleet_status()
offline = check_offline_agents(hours_threshold=4)
```

## Pitfalls

### urgency CHECK constraint
The `knowledge_bridge` table (and `a2a_messages`) has a CHECK constraint requiring `urgency IN ('routine', 'important', 'critical')`. Using `urgency='normal'` will fail with a constraint violation.

### knowledge_bridge column names
When posting to the knowledge bridge, use `sender`, `target`, `subject`, `body` — NOT `source`, `message`, `topic`, `link_url`.

### Agent name uniqueness
Agent names are unique per ecosystem. If two agents use the same name, subscription conflicts occur. Use the pattern `{ecosystem}-{role}` (e.g., `oliabo-lead`, `dealsdesk`).

## Integration Pattern

When research discovers new findings, route them through the broker:

```python
from a2a_broker import publish

# Route market signal to Oliabo Lead
publish("intel", "oliabo-deep-research", "Market signal detected", {
    "signal_type": "trend",
    "description": "Rising demand for probiotic content",
    "strength": "moderate",
}, urgency="routine")
```

## See Also

- `ecosystem-utilities` skill — full reference for all ecosystem utilities
- `a2a-protocol` skill — JSON-RPC A2A hub protocol (for real-time messaging)
- `redis-a2a-integration` skill — Redis pub/sub bridge pattern