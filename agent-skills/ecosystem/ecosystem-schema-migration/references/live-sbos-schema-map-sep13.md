# Live SBOS Schema Map — Sep 13, 2026

## Context

This is a **read-only inspection** of the live production database `ecosystem_central` on K11-Alpha. The goal was to identify the actual tables/columns needed for a production SBOS agent fleet before any writes or changes.

**Method:** `psql -h localhost -U successbrian -d ecosystem_central` with `\d <table>` for each table, plus `curl` for endpoint checks. No writes were performed.

---

## 1. Core Task/Goal/Project Hierarchy

### `successbrian_os.tasks` — Main task table (schema: successbrian_os)

| Column | Type | Nullable | Default | Notes |
|--------|------|----------|---------|-------|
| `id` | bigint | no | `nextval('successbrian_os.tasks_id_seq')` | Primary key |
| `assigned_to` | text | no | — | Agent responsible |
| `assigned_by` | text | no | — | Who assigned |
| `title` | text | no | — | Task title |
| `description` | text | yes | — | Task description |
| `priority` | text | yes | `'normal'` | Priority level |
| `status` | text | yes | `'pending'` | Task status |
| `source_outbox_id` | bigint | yes | — | FK to `successbrian_os.outbox(id)` |
| `completed_at` | timestamptz | yes | — | Completion timestamp |
| `created_at` | timestamptz | yes | `now()` | Creation time |
| `goal_id` | integer | yes | — | References `public.goals(id)` (no FK constraint) |
| `project_id` | integer | yes | — | References `public.projects(id)` (no FK constraint) |
| `target_date` | date | yes | — | Current target date |
| `original_date` | date | yes | — | Original planned date |
| `gate_key` | text | yes | — | Gate identifier |
| `progress_pct` | integer | yes | `0` | Progress percentage |
| `estimated_hours` | numeric | yes | — | Estimated hours |
| `actual_hours` | numeric | yes | — | Actual hours |
| `task_notes` | text | yes | — | Additional notes |
| `updated_at` | timestamptz | yes | — | Last update |
| `stale_flag` | text | yes | — | Staleness indicator |

**Indexes:** `tasks_pkey`, `idx_tasks_assigned_to`, `idx_tasks_goal_id`, `idx_tasks_status`

**Triggers:** `resolve_issue_trigger` AFTER UPDATE — resolves linked issues when task completes

**Key observation:** `goal_id` and `project_id` are plain integer columns with NO foreign-key constraints to `public.goals` or `public.projects`. The only FK is `source_outbox_id` → `successbrian_os.outbox(id)`.

### `public.goals` — Goal table (schema: public)

| Column | Type | Nullable | Default | Notes |
|--------|------|----------|---------|-------|
| `id` | integer | no | `nextval('goals_id_seq')` | Primary key |
| `title` | text | no | — | Goal title |
| `description` | text | yes | — | Description |
| `status` | text | yes | `'active'` | `active`/`completed`/`cancelled`/`blocked` |
| `priority` | text | yes | `'medium'` | `low`/`medium`/`high`/`critical` |
| `source` | text | yes | — | Origin/source |
| `source_id` | integer | yes | — | Source record ID |
| `created_by` | text | yes | — | Creator |
| `completed_at` | timestamptz | yes | — | Completion time |
| `created_at` | timestamptz | yes | `now()` | Creation time |
| `updated_at` | timestamptz | yes | `now()` | Update time |
| `progress_pct` | integer | yes | `0` | Progress percentage |
| `initiative_id` | integer | yes | — | FK to `public.initiatives(id)` |

**Indexes:** `goals_pkey`, `goals_initiative_id_fkey`

**Referenced by:** `goal_metrics(goal_id)`, `projects(goal_id)`

### `public.projects` — Project table (schema: public)

| Column | Type | Nullable | Default | Notes |
|--------|------|----------|---------|-------|
| `id` | integer | no | `nextval('projects_id_seq')` | Primary key |
| `goal_id` | integer | yes | — | FK to `public.goals(id)` ON DELETE SET NULL |
| `title` | text | no | — | Project title |
| `description` | text | yes | — | Description |
| `status` | text | yes | `'planning'` | `planning`/`active`/`completed`/`cancelled`/`blocked`/`paused` |
| `priority` | text | yes | `'medium'` | `low`/`medium`/`high`/`critical` |
| `lead_agent` | text | yes | — | Responsible agent |
| `created_by` | text | yes | — | Creator |
| `started_at` | timestamptz | yes | — | Start time |
| `completed_at` | timestamptz | yes | — | Completion time |
| `created_at` | timestamptz | yes | `now()` | Creation time |
| `updated_at` | timestamptz | yes | `now()` | Update time |
| `progress_pct` | integer | yes | `0` | Progress percentage |

**Indexes:** `projects_pkey`

**Referenced by:** `successbrian_os.tasks(project_id)` — but NO FK constraint

---

## 2. Brian's Personal Planning

### `public.brian_goals` — Brian's personal development goals

Rich table with `goal_name`, `goal_slug`, `category`, `description`, `target_date`, `current_level` (beginner→expert), `target_level`, `priority`, `status` (not_started/in_progress/paused/completed/maintained), `progress_pct`, `time_investment_hours_per_week`, `budget_allocated`, `success_metrics` (jsonb), `related_income_streams` (text[]), `related_content_ideas` (integer[]), `learning_resources` (jsonb), `milestones` (jsonb), `accountability_partner`, `notes`, timestamps.

### `public.brian_todo` — Brian's action items / to-do list

Columns: `id`, `priority`, `category`, `action`, `context_json`, `status` (pending/in_progress/completed), `due_date`, `estimated_value`, `expected_roi_pct`, `created_at`, `updated_at`, `completed_at`, `notes`.

---

## 3. Inter-Agent Communication & Knowledge

### `successbrian_os.outbox` — Inter-agent message queue

Columns: `id` (bigint), `source_agent` (text, not null), `message_type` (text, default `'broadcast'`), `target_agent` (text), `subject` (text, not null), `body` (text, not null), `priority` (text, default `'normal'`), `delivered_at` (timestamptz), `created_at` (timestamptz, default `now()`).

**Indexes:** `outbox_pkey`, `idx_outbox_created`, `idx_outbox_delivered`

**Referenced by:** `successbrian_os.tasks(source_outbox_id)`

### `public.successbrian_outbox` — Telegram delivery queue (svc daemon)

Columns: `id` (bigint), `agent` (text), `message_text` (text), `urls` (text), `priority` (integer, default 2), `telegram_message_id` (bigint), `telegram_chat_id` (bigint), `created_at` (timestamptz, default `now()`).

**Trigger:** `clamp_outbox_priority_trigger` BEFORE INSERT

**Status semantics:** `telegram_message_id IS NULL` = unpicked, `-1` = queued to Redis, `>0` = delivered to Telegram.

### `public.intel_buffer` — Meghan's decision pipeline buffer

Columns: `id` (bigint), `source_agent` (text), `target_agent` (text), `content` (text), `category` (text), `title` (text), `priority` (integer), `acknowledged` (boolean, default false), `created_at` (timestamptz, default `now()`).

**Key observation:** Meghan writes decisions here, NOT to `successbrian_os.outbox`. The `meghan_intel_bridge.py` cron processes unacknowledged rows and pushes to `public.successbrian_outbox` + Redis.

### `public.knowledge_bridge` — Cross-agent knowledge transfer

Columns: `id` (integer), `source_agent` (varchar(100)), `target_agent` (varchar(100)), `message` (text), `urgency` (varchar(20), default `'normal'`), `created_at` (timestamp without time zone, default `now()`), `read_at` (timestamptz), `read_count` (integer, default 0), `last_read_by` (text).

### `altair.a2a_messages` — Agent-to-Agent message queue

Columns: `id` (integer), `topic` (varchar(100), not null), `sender` (varchar(100), not null), `target` (varchar(200), not null), `subject` (varchar(500)), `body` (text), `urgency` (varchar(20), default `'routine'`), `read` (boolean, default false), `read_by` (text[], default `'{}'`), `expires_at` (timestamptz), `created_at` (timestamptz, default `now()`), `delivered_at` (timestamptz).

**Indexes:** `a2a_messages_pkey`, `idx_a2a_messages_sender`, `idx_a2a_messages_target`, `idx_a2a_messages_topic`, `idx_a2a_messages_unread`

**FK:** `a2a_messages_topic_fkey` → `a2a_topics(topic_name)`

### `altair.a2a_topics` — Topic definitions

Columns: `id` (integer), `topic_name` (varchar(100), unique), `description` (text), `default_target` (varchar(200)), `urgency` (varchar(20), default `'routine'`), `ttl_hours` (integer, default 72), `created_by` (varchar(100)), `created_at` (timestamptz, default `now()`), `active` (boolean, default true).

### `altair.a2a_subscriptions` — Agent topic subscriptions

Columns: `id` (integer), `agent_name` (varchar(100), not null), `topic` (varchar(100), not null), `active` (boolean, default true), `created_at` (timestamptz, default `now()`).

**Constraint:** Unique `(agent_name, topic)`; FK `a2a_subscriptions_topic_fkey` → `a2a_topics(topic_name)`

---

## 4. Monitoring & Telemetry

### `altair.os_agent_status` — Real-time agent health

Columns: `id` (integer), `ecosystem` (varchar(100), default `'successbrian-os'`), `agent_name` (varchar(100), not null), `status` (varchar(20), default `'unknown'`), `last_seen` (timestamptz, default `now()`), `metadata` (jsonb, default `'{}'`).

**Constraints:** Unique `(ecosystem, agent_name)`

### `altair.msv_spotchecks` — MVS quality assurance checks

Columns: `id` (bigint), `check_time` (timestamp without time zone, not null, default `now()`), `overall_status` (varchar(20), not null), `checks` (jsonb, not null).

**Index:** `idx_msv_spotchecks_time` (check_time DESC)

### `altair.event_log` — Centralized event logging

Columns: `id` (integer), `event_type` (varchar(50), not null), `source` (varchar(100)), `summary` (text, not null), `details` (jsonb), `severity` (varchar(10), default `'info'`), `created_at` (timestamptz, default `now()`).

**Severity values:** `critical`/`warning`/`info`/`debug`

### `altair.second_brain` — Long-term knowledge base

Columns: `id` (bigint), `topic` (text, not null), `category` (text, not null, default `'general'`), `content` (text, not null), `confidence` (text, not null, default `'high'`), `source` (text), `verification` (text, not null, default `'direct_query'`), `confirmed_at` (timestamptz, not null, default `now()`), `expires_at` (timestamptz, not null), `session_id` (text), `tags` (text[]), `created_at` (timestamptz, not null, default `now()`), `updated_at` (timestamptz, not null, default `now()`).

**Indexes:** `second_brain_pkey`, `idx_second_brain_category`, `idx_second_brain_expires`, `idx_second_brain_tags` (GIN), `idx_second_brain_topic`

**Trigger:** `trg_second_brain_updated` BEFORE UPDATE — updates timestamp

---

## 5. Integration Endpoints Verified

### AnythingLLM
- **Status:** Online and responding
- **Endpoint:** `curl -s http://localhost:3000/api/ping` → `{"online":"true"}`
- **Port:** 3000 (confirmed via direct HTTP check)
- **Note:** Port 8080 returns `{"detail":"Not Found"}`; port 3030/3031 are not used for AnythingLLM.

### A2A (Agent-to-Agent)
- **Status:** Functional via database tables (`altair.a2a_*`)
- **Components:** `a2a_messages` (queue), `a2a_topics` (topics), `a2a_subscriptions` (memberships), `a2a_agents` (registry)
- **Note:** `a2a_agents` has columns: `id`, `agent_name` (unique), `agent_type` (default `'vp'`), `status` (default `'unknown'`), `last_seen`, `metadata` (jsonb), `created_at`.

### Tailscale
- **Status:** Used for node-to-node communication
- **Pattern:** `memory_writer` user, peer auth, Unix sockets for local DB access
- **Note:** `memory_writer` may not exist on remote nodes (K11/Node Zero). Verify with `SELECT usename FROM pg_user WHERE usename = 'memory_writer';`

### N8N
- **Status:** Integrated via outbox and AnythingLLM API bridges
- **Note:** No separate schema; coordination happens through the outbox tables and AnythingLLM integration.

---

## 6. Recommended SQL Contracts

### Task integrity check (goal/project linkage)
```sql
SELECT t.id, t.title, g.title AS goal, p.title AS project
FROM successbrian_os.tasks t
LEFT JOIN public.goals g ON t.goal_id = g.id
LEFT JOIN public.projects p ON t.project_id = p.id
WHERE t.status != 'completed';
```

### Agent health dashboard
```sql
SELECT * FROM altair.os_agent_status
ORDER BY last_seen DESC;
```

### Recent inter-agent messages
```sql
SELECT * FROM successbrian_os.outbox
WHERE created_at >= NOW() - INTERVAL '24 hours'
ORDER BY created_at DESC;
```

### Meghan decision backlog
```sql
SELECT COUNT(*), MAX(created_at)
FROM public.intel_buffer
WHERE acknowledged = false;
```

### Knowledge bridge activity
```sql
SELECT * FROM public.knowledge_bridge
WHERE created_at >= NOW() - INTERVAL '7 days'
ORDER BY created_at DESC;
```

### Recent events
```sql
SELECT * FROM altair.event_log
WHERE created_at >= NOW() - INTERVAL '48 hours'
ORDER BY created_at DESC;
```

### Task progress by status
```sql
SELECT status, COUNT(*) as cnt
FROM successbrian_os.tasks
GROUP BY status;
```

---

## 7. Key Observations & Warnings

1. **`successbrian_os.tasks` is the core task table** — it has `goal_id` and `project_id` but NO FK constraints to `public.goals` or `public.projects`.
2. **`public.goals` → `public.projects` → `successbrian_os.tasks`** is the effective hierarchy.
3. **`public.brian_goals` and `public.brian_todo`** are personal supplements, not the core task hierarchy.
4. **`successbrian_os.outbox`** is the inter-agent queue; **`public.successbrian_outbox`** is the Telegram delivery queue.
5. **`public.intel_buffer`** is Meghan's decision buffer — do NOT look for Meghan in `successbrian_os.outbox`.
6. **`altair.a2a_*`** tables provide the A2A communication layer with topics and subscriptions.
7. **`altair.os_agent_status`** provides real-time agent health.
8. **`altair.msv_spotchecks`** provides MVS quality assurance.
9. **`altair.event_log`** is the centralized event source.
10. **`altair.second_brain`** is the long-term knowledge base with expiration and tags.
11. **AnythingLLM is on port 3000** — confirmed online via `/api/ping`.
12. **No writes were performed** during this inspection.
