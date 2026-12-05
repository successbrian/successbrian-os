# knowledge_bridge Schema — Actual Structure

## WARNING
There are TWO knowledge_bridge tables in two different databases. Always use the one in the correct database for your target.

## Database 1: ecosystem_central.public.knowledge_bridge
```\n| Column       | Type                | Nullable | Default                           |\n|--------------|---------------------|----------|-----------------------------------|\n| id           | integer             | not null | nextval('knowledge_bridge_id_seq')|\n| source_agent | varchar(100)        |          |                                   |\n| target_agent | varchar(100)        |          |                                   |\n| message      | text                |          |                                   |\n| urgency      | varchar(20)         |          | 'normal'::character varying       |\n| created_at   | timestamp           |          | now()                             |\n| read_at      | timestamp with tz   |          |                                   |\n| read_count   | integer             |          | 0                                 |\n| last_read_by | text                |          |                                   |\n```\
Correct INSERT syntax:
```sql
INSERT INTO public.knowledge_bridge
  (source_agent, target_agent, message, urgency, created_at)
VALUES
  ('enrichment-people', 'altair', 'Enrichment-People heartbeat [HH:MM]: N records enriched.', 'high', now());
```

## Database 2: people_unified.knowledge_bridge
```\n| Column       | Type                | Nullable | Default                           |\n|--------------|---------------------|----------|-----------------------------------|\n| id           | integer             | not null |                                   |\n| agent_name   | text                |          |                                   |\n| intel_type   | text                |          |                                   |\n| severity     | text                |          |                                   |\n| title        | text                |          |                                   |\n| summary      | text                |          |                                   |\n| full_report  | text                |          |                                   |\n| source_urls  | ARRAY               |          |                                   |\n| raw_data     | jsonb               |          |                                   |\n| processed_at | timestamp           |          |                                   |\n```\
Correct INSERT syntax:
```sql
INSERT INTO knowledge_bridge (agent_name, intel_type, severity, title, summary, raw_data, processed_at)
VALUES ('altair', 'enrichment', 'info', 'Heartbeat [HH:MM]', 'Summary text', '{"records_enriched": 20}', now());
```

## Wrong Schema (DO NOT USE — appears in SOUL.md and many session scripts)
```
from_agent, target, topic, content, priority, created_at
```
These columns DO NOT EXIST in EITHER database.

## Common Mistake Pattern
Many scripts and SOUL.md use:
- `from_agent` → should be `source_agent` (ecosystem_central) or `agent_name` (people_unified)
- `target` → should be `target_agent` (ecosystem_central only)
- `topic` → column doesn't exist in ecosystem_central; use `title` in people_unified
- `content` → should be `message` (ecosystem_central) or `summary` (people_unified)
- `priority` → should be `urgency` (ecosystem_central) or `severity` (people_unified)

## Source
ecosystem_central schema verified Oct 7 2026. people_unified schema verified Oct 9 2026. verification=direct_query