# DB Schema Inventory — Verified Aug 10, 2026

Complete inventory of the `altair` database on K11-Alpha (localhost). All tables are in the `public` schema unless noted.

## NEW — Gemini Ecosystem Tables (Aug 10, 2026 02:00 CDT)

### `public.gemini_search_queue`
Vera's 3-tier Gemini worker queue. Agents INSERT, Vera processes every 3 min.

| Column | Type | Notes |
|--------|------|-------|
| id | SERIAL PK | |
| requesting_agent | TEXT | Who asked |
| prompt | TEXT | The search query |
| model_preference | TEXT | gemini-2.5-flash (default) |
| priority | INT 1-10 | 1=urgent, 10=whenever |
| status | TEXT | pending, processing, done, failed, needs_grounding |
| result_text | TEXT | Gemini's answer |
| grounding_chunks | INT | Count of web sources used |
| thought_tokens | INT | |
| output_tokens | INT | |
| total_tokens | INT | |
| error_message | TEXT | |
| created_at | TIMESTAMPTZ | |
| processed_at | TIMESTAMPTZ | |

### `public.fleet_knowledge`
Permanent Q&A store. All agents can query for prior answers.

| Column | Type | Notes |
|--------|------|-------|
| id | SERIAL PK | |
| source_agent | TEXT | Which agent asked |
| prompt | TEXT | |
| result | TEXT | Truncated to 5000 chars |
| tier | INT | 1=web, 2=grounded, 3=bare |
| created_at | TIMESTAMPTZ | |

### `public.gemini_grounding_usage`
Per-request audit log. Tracks every Gemini API call with grounding.

| Column | Type | Notes |
|--------|------|-------|
| id | SERIAL PK | |
| model_id | TEXT | gemini-2.5-flash etc |
| prompt_label | TEXT | agent/tier label |
| search_used | BOOL | Did it use grounding? |
| grounding_chunks | INT | Count |
| thought_tokens | INT | |
| output_tokens | INT | |
| total_tokens | INT | |
| created_at | TIMESTAMPTZ | |

### `public.gemini_quota_state`
Monthly quota counter. Auto-resets on 1st of month (midnight Pacific = 2am CDT).

| Column | Type | Notes |
|--------|------|-------|
| id | SERIAL PK | |
| quota_type | TEXT | 'grounding_searches' |
| monthly_limit | INT | 5000 |
| used_this_month | INT | Rolling counter |
| last_reset_at | TIMESTAMPTZ | |
| next_reset_at | TIMESTAMPTZ | |
| updated_at | TIMESTAMPTZ | |

## Public Schema Tables (by owner)

### Owned by `successbrian`
| Table | Key Columns |
|-------|------------|
| `agent_dreams` | id, agent, category, title, content, key_findings (jsonb), metadata (jsonb), created_at |
| `content_queue` | — |
| `domain_ideas` | — |
| `gemma4_training` | — |
| `opportunity_mine` | — |
| `saturday_round1` | — |

### Owned by `altair`
| Table | Key Columns |
|-------|------------|
| `knowledge_bridge` | id, target, source, message, created_at |

### Owned by `postgres`
| Table | Key Columns |
|-------|------------|
| `action_items` | — |
| `brian_decisions` | — |
| `event_log` | — |
| `issues` | id, title, domain, severity, status, discovered_at, resolved_at, resolution_notes |

## Calendar Schema (owned by `postgres`)

Tables: `calendar.systems`, `calendar.blocks`, `calendar.overrides`
View: `calendar.effective_day` — columns: date, system, start_time, end_time, status, label, reason

**Access:** Only `postgres` superuser can query `calendar.effective_day`. `successbrian` gets "permission denied for schema calendar."

## NOT Existing (despite AGENTS.md references)

- `public.question_engine` — does NOT exist
- `altair.agent_dreams` — table is in `public`, not `altair` schema
- `altair.knowledge_bridge` — table is in `public`, not `altair` schema
- `altair.sbos_training` — not found in this scan
- `altair.sbos_huddle_prep` — not found in this scan

## Pre-Flight Query Patterns (corrected)

```sql
-- Agent dreams (successbrian user works)
SELECT agent, title, LEFT(content, 200), created_at
FROM public.agent_dreams
WHERE created_at > NOW() - INTERVAL '24 hours'
ORDER BY created_at DESC;

-- Knowledge bridge (MUST use altair DB user)
SELECT source, target, LEFT(message, 200), created_at
FROM public.knowledge_bridge
WHERE target IN ('meghan-alpha', 'altair', 'all')
  AND created_at > NOW() - INTERVAL '1 hour'
ORDER BY created_at DESC;

-- Calendar (MUST use postgres DB user)
SELECT date::date, system, start_time, end_time, status, label, reason
FROM calendar.effective_day
WHERE date::date >= CURRENT_DATE
ORDER BY date, start_time;
```

## Common Query Errors & Fixes

| Error | Cause | Fix |
|-------|-------|-----|
| `permission denied for schema calendar` | Using `successbrian` or `memory_writer` | Use `postgres` user: `psql -U postgres` |
| `permission denied for table knowledge_bridge` | Using `successbrian`, owner is `altair` | Use `altair` user: `psql -U altair` |
| `permission denied for table issues` | Using `successbrian`, owner is `postgres` | Use `postgres` user: `psql -U postgres` |
| `relation "public.question_engine" does not exist` | Table doesn't exist | Skip this check — no question_engine table |
| `column "agent_name" does not exist` | Wrong column name | Use `agent` (singular) |
| `column "from_agent" does not exist` | Wrong column name | Use `source` |
| `column "dream_text" does not exist` | Wrong column name | Use `content` |
| `column "note" does not exist` (calendar) | Wrong column name | Use `label` |

## AGENTS.md Pre-Flight References That Are Stale

The AGENTS.md pre-flight checklist references:
1. `altair.agent_dreams` → should be `public.agent_dreams`
2. `altair.knowledge_bridge` → should be `public.knowledge_bridge`
3. `altair.question_engine` → table does NOT exist
4. `check_brian_schedule.sh` at `/home/agents/workspace/scripts/` → script does NOT exist; use raw SQL

These are noted here for reference — AGENTS.md is a workspace file, not a skill. The corrections should be applied to AGENTS.md directly.
