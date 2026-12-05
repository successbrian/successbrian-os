# ecosystem_central.altair Table Schema Discovery

Discovered 2026-11-02 during daily ecosystem assessment. These column names were verified against the live DB — DO NOT assume from SOUL.md, memory, or intuition.

## system_health_checks (altair schema)

| Column | Type | Notes |
|--------|------|-------|
| id | | Primary key |
| check_name | text | e.g., "scraper_health", "msv_production", "search_engine_health" |
| status | text | healthy, degraded, critical |
| details | jsonb | Full status object (NOT flat columns) |
| created_at | timestamp | Check timestamp |

**Example details content**: `{"check": "msv_production", "status": "critical", "last_6h": 0, "pending": 8129206, "threshold_min": 400, "threshold_critical": 200}`

## cron_jobs (successbrian_os schema)

| Column | Type | Notes |
|--------|------|-------|
| id | | Primary key |
| job_slug | text | |
| name | text | Human-readable job name |
| command | text | |
| goal_cluster | text | |
| priority | text | |
| primary_time | text | |
| fallback_1_time | text | |
| fallback_2_time | text | |
| status | text | active, paused, etc. |
| healthcheck_ping_url | text | |
| last_run_at | timestamp | |
| run_count_today | int | |
| created_at | timestamp | |
| updated_at | timestamp | |

**Query**: `SELECT name, status, last_run_at, run_count_today FROM successbrian_os.cron_jobs ORDER BY last_run_at DESC LIMIT 15;`

## a2a_agents (altair schema)

| Column | Type | Notes |
|--------|------|-------|
| id | | Primary key |
| agent_name | text | e.g., "content-factory", "dealsdesk", "oliabo-lead" |
| agent_type | text | vp, executor, etc. |
| status | text | online, active, offline |
| last_seen | timestamp | Last heartbeat (NOT last_heartbeat) |
| metadata | jsonb | |
| created_at | timestamp | |

**Query**: `SELECT agent_name, agent_type, status, last_seen FROM altair.a2a_agents ORDER BY agent_name;`

## agent_dreams (altair schema)

| Column | Type | Notes |
|--------|------|-------|
| id | | Primary key |
| agent_name | text | NOT agent |
| dream_type | text | heartbeat, fix, etc. |
| summary | text | NOT content — first line of the dream |
| details | text | Full dream content |
| metrics | text | |
| created_at | timestamp | |

**Query**: `SELECT agent_name, dream_type, summary, created_at FROM altair.agent_dreams WHERE created_at > NOW() - INTERVAL '24 hours' ORDER BY created_at DESC LIMIT 5;`

## knowledge_bridge (altair schema)

| Column | Type | Notes |
|--------|------|-------|
| id | | Primary key |
| sender | text | Who sent it |
| target | text | e.g., "oliabo-lead", "altair", "all" |
| subject | text | Brief subject line |
| body | text | Full message body |
| urgency | text | routine, important, critical |
| created_at | timestamp | |
| read_at | timestamp | NULL = unread |

**Query**: `SELECT sender, target, subject, LEFT(body, 100), urgency, created_at FROM altair.knowledge_bridge WHERE created_at > NOW() - INTERVAL '24 hours' ORDER BY created_at DESC LIMIT 5;`

## v4pro_balance_history (successbrian_os schema)

| Column | Type | Notes |
|--------|------|-------|
| id | | Primary key |
| checked_at | timestamp | When balance was checked |
| available | boolean | True = credits available, False = exhausted |
| usd | numeric | Balance in USD (can be negative) |
| source | text | e.g., "v4pro_state_checker.py" |

**Query**: `SELECT checked_at, available, usd, source FROM successbrian_os.v4pro_balance_history ORDER BY checked_at DESC LIMIT 1;`

## Common Patterns

- ecosystem_central.altair tables use JSONB for structured details (system_health_checks.details, a2a_agents.metadata)
- Cron jobs use `successbrian_os.cron_jobs`, NOT `altair.cron_jobs` or `public.cron_jobs`
- A2A agents use `last_seen` NOT `last_heartbeat`
- Agent dreams use `summary` (brief) and `details` (full), NOT `content`
- Knowledge bridge in altair.altair has 8 columns (sender/target/subject/body/urgency/created_at/read_at), different from public.knowledge_bridge (7 columns)
