# SuccessBrian OS Kernel Tables — Updated Jul 28, 2026

Original kernel established Jul 22. Expanded Jul 28 after full-stack integration test.

## Core Tables (ecosystem_central.successbrian_os)

### outbox — Universal Message Bus
Every agent reads/writes here. Replaces altair.knowledge_bridge as primary comms channel.

| Column | Type | Purpose |
|--------|------|---------|
| id | bigserial | PK |
| source_agent | text | Who sent it |
| message_type | text | 'broadcast', 'direct', etc. |
| target_agent | text | NULL=all, or specific agent name |
| subject | text | Subject line |
| body | text | Message body |
| priority | text | 'low','normal','high','critical' |
| delivered_at | timestamptz | NULL=pending, set when delivered |
| created_at | timestamptz | Auto |

### tasks — Task Queue
Agents load tasks, dispatcher executes them.

| Column | Type | Purpose |
|--------|------|---------|
| id | serial | PK |
| assigned_to | text | Which agent owns this |
| assigned_by | text | Who created it |
| title | text | Task title |
| description | text | Details |
| priority | text | 'critical','high','normal','low' |
| status | text | 'pending','in_progress','done','blocked' |
| completed_at | timestamptz | When done |

### logs — Structured Logging
All agents log here. No file-based logs.

| Column | Type | Purpose |
|--------|------|---------|
| id | bigserial | PK |
| source_agent | text | Who logged |
| log_level | text | 'debug','info','warn','error','critical' |
| component | text | What subsystem |
| message | text | Description |
| details | jsonb | Structured metadata |
| hostname | text | Which machine |
| created_at | timestamptz | Auto |

### agents — Agent Registry (NEW Jul 28)
Single source of truth for every agent in the ecosystem.

| Column | Type | Purpose |
|--------|------|---------|
| id | serial | PK |
| agent_name | text | Unique identifier |
| display_name | text | Human-readable |
| role | text | What they do |
| status | text | 'active','idle','dead','developing' |
| heartbeat_frequency | text | '5m','1h','daily' |
| profile_path | text | Hermes profile if applicable |
| systemd_service | text | systemd unit if applicable |
| python_daemon | text | Custom daemon path |
| description | text | What they own |
| dependencies | text[] | Other agents they depend on |
| last_seen | timestamptz | Last activity |
| registered_at | timestamptz | When added |

## Integration Pattern

Every agent at startup:
1. Connect to `ecosystem_central`
2. Check `tasks` for pending work
3. Read `outbox` for messages addressed to them
4. Log startup to `logs`

Every agent at heartbeat:
1. Check `tasks` — grab highest priority pending
2. Do work
3. Log to `logs`
4. Broadcast findings to `outbox`

## Views

### vw_daily_outreach
Aggregates sends/opens/clicks by agent and channel from email_recipients.

### dash_agent_health
Outbox activity by source agent in last 24h.
