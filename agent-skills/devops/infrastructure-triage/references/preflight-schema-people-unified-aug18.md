# Pre-Flight Schema in `people_unified` — Verified Aug 18, 2026

The AGENTS.md pre-flight references three tables that DO NOT resolve as written. This cost a
full detour on Aug 18 when every pre-flight query errored. Verified reality in the
`people_unified` database (the DB the `calendar.sh` pre-flight actually uses):

## What actually exists

| AGENTS.md says | Reality (people_unified) |
|----------------|--------------------------|
| `altair.agent_dreams` (subject, body) | EXISTS in `altair` schema, but columns are different (see below) |
| `altair.knowledge_bridge` (from_agent, subject, target, created_at) | EXISTS but in `public` schema, different columns |
| `altair.question_engine` (from_agent, question, target, answered_at) | DOES NOT EXIST (no question_engine table in any schema) |

## `altair.agent_dreams` — actual columns

```
id, from_agent (default 'lyra'), category (default 'daily_dream'), title,
dream_summary, dream_findings (jsonb), hard_questions (jsonb), money_ideas (jsonb),
flags_for_human (bool), created_at (timestamptz)
```

NOT `subject`/`body`. Use `title` + `dream_summary` for content. A `lead_scraper.agent_dreams`
also exists (separate table, don't confuse).

## `public.knowledge_bridge` — actual columns

```
id, agent_name (default 'onetrade'), intel_type, severity (default 'info'), title,
summary, full_report, source_urls (text[]), raw_data (jsonb), processed_at (timestamp)
```

NOT `from_agent`/`target`/`created_at`. It is an intel feed (`agent_name`, `intel_type`,
`severity`, `title`, `summary`), not a message router. The A2A inbox file (`~/A2A-INBOX.md`)
carries the cross-agent message traffic that AGENTS.md attributes to `knowledge_bridge`/`question_engine`.

## Correct pre-flight queries (people_unified, sudo -u postgres)

```sql
-- Agent dreams (last 24h)
SELECT from_agent, title, dream_summary, flags_for_human, created_at
FROM altair.agent_dreams
WHERE created_at > NOW() - INTERVAL '24 hours'
ORDER BY created_at DESC;

-- Knowledge bridge / intel (last 1h)
SELECT agent_name, intel_type, severity, title, processed_at
FROM public.knowledge_bridge
WHERE processed_at > NOW() - INTERVAL '1 hour'
ORDER BY processed_at DESC;

-- question_engine: SKIP — table does not exist
```

## Notes

- The `altair` database (documented in `references/db-schema-inventory-aug10.md`) is a SEPARATE
  database from `people_unified` and has a DIFFERENT `public.agent_dreams` (columns `agent`,
  `content`) and `public.knowledge_bridge` (columns `target`, `source`, `message`). The fleet
  dreams/intel the pre-flight actually cares about live in `people_unified` — confirm which DB
  a given script connects to before trusting either inventory.
- The pre-flight schedule script is at `/home/agents/workspace/scripts/calendar.sh` (NOT
  `check_brian_schedule.sh`), and it queries `life_calendar.events` via `sudo -u postgres psql -d people_unified`.
