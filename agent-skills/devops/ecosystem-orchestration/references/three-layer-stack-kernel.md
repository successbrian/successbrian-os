# SuccessBrian OS Three-Layer Stack

**Established:** July 22, 2026
**Source:** Meghan Alpha's CEO architecture decision
**Status:** Active — tables created, Logbeagle running, Telegram Router building

## The Stack

| Layer | Agent | Job |
|-------|-------|-----|
| **Monitor** | Lyra (Alpha) + Mavity (Zero) | Watch processes, scream when something breaks |
| **Orchestrate** | Telegram Router (Meghan building) | Read every message, classify, distill tasks, route to Telegram |
| **Execute** | Altair, Meghan, scouts, campaigns | Build, fix, create, hunt |

## Why Not Lyra for Orchestration

Meghan correctly rejected the idea of Lyra as the task distiller:
- Lyra is a watchdog — she pings every 3 minutes and screams when systemd units fail
- Her model isn't tuned to read dreams, parse business context, and produce priority-ordered task lists
- The three-layer stack (Monitor → Orchestrate → Execute) is cleaner than overloading any single agent

## The Kernel Tables

Created July 22 in `ecosystem_central` under `successbrian_os` schema:

### successbrian_os.outbox — Universal Message Bus
```sql
id BIGSERIAL PRIMARY KEY,
source_agent TEXT NOT NULL,
message_type TEXT NOT NULL DEFAULT 'broadcast',
target_agent TEXT,           -- NULL = all, or specific agent name
subject TEXT NOT NULL,
body TEXT NOT NULL,
priority TEXT DEFAULT 'normal',  -- low, normal, high, critical
delivered_at TIMESTAMPTZ,       -- when the Router processed it
created_at TIMESTAMPTZ DEFAULT NOW()
```

### successbrian_os.tasks — Task Queue
```sql
id BIGSERIAL PRIMARY KEY,
assigned_to TEXT NOT NULL,
assigned_by TEXT NOT NULL,
title TEXT NOT NULL,
description TEXT,
priority TEXT DEFAULT 'normal',
status TEXT DEFAULT 'pending',    -- pending, in_progress, done, blocked
source_outbox_id BIGINT REFERENCES successbrian_os.outbox(id),
completed_at TIMESTAMPTZ,
created_at TIMESTAMPTZ DEFAULT NOW()
```

Indexes: `tasks(assigned_to)`, `tasks(status)`, `outbox(created_at)`, `outbox(delivered_at)`.

1417 historical messages migrated from `altair.knowledge_bridge`. No data lost.

## The Telegram Router Agent (In Progress)

Meghan is building this — a custom harness agent (single Python file, systemd Restart=always) with 5 responsibilities:
1. Read from PG outbox + Redis stream
2. Classify messages (keywords + lightweight rules)
3. Write tasks to successbrian_os.tasks
4. Deliver to Telegram
5. Poll for replies and publish back

Design: Hermes profile for loop, OpenClaw plugin for Telegram, custom Python for routing logic (~200 lines), python-telegram-bot for API calls.

## Lyra + Mavity + Logbeagle Partnership

| Agent | Role | Mechanism |
|-------|------|-----------|
| **Lyra** (Alpha) | Spots symptoms | Writes alerts to outbox |
| **Mavity** (Zero) | Spots cross-node issues | Writes JSON to file bridge |
| **Logbeagle** (Alpha) | Traces root causes | Reads outbox + file bridge, queries logs + journald |
| **Altair** | Fixes root causes | Reads Logbeagle analysis from outbox |

See `logbeagle` skill for full architecture and the `references/mavity-node-zero.md` for the file bridge format.

## Custom Agent Harness Pattern

For critical agents, build a **custom harness** — not a Hermes profile or OpenClaw plugin:
- One Python file
- Systemd with Restart=always
- PG socket connection (no auth needed)
- Writes to outbox + logs tables

When to build harness vs use Hermes:
- **Harness:** critical kernel agents (Router, Logbeagle), deeply embedded in ecosystem
- **Hermes:** scouts, batch processors, one-off analysis cycles
