# Verified Ecosystem Queries for Gemini Collab Pre-Brief
**Compiled: 2026-09-17 | Updated Sep 19 2026 with confirmed schema findings**
Connection: `psql -h /var/run/postgresql -U successbrian -d altair`

## Schema Verification (run BEFORE every query batch)
```sql
\d public.second_brain
\d public.monitoring_system_health
\d public.content_queue
\d public.knowledge_bridge
\d public.brian_decisions       -- owned by postgres, permission denied for successbrian
```

## Second Brain (recent facts)
```sql
SELECT id, topic, category, content, confidence, source, verification, tags, created_at
FROM public.second_brain
ORDER BY created_at DESC LIMIT 10;
```

## Monitoring Health (recent checks)
```sql
SELECT check_name, status, checked_at
FROM public.monitoring_system_health
ORDER BY checked_at DESC LIMIT 5;
```

## Monitoring Details (JSON content)
```sql
SELECT check_name, status, details->>'note' as note, checked_at
FROM public.monitoring_system_health
WHERE checked_at > '2026-09-17 00:00:00'
ORDER BY checked_at DESC LIMIT 8;
```

## Knowledge Bridge (cross-agent messages)
```sql
SELECT id, target, content, created_at
FROM public.knowledge_bridge
WHERE target IN ('altair','all')
ORDER BY created_at DESC LIMIT 10;
```

## Question Engine Backup (unanswered questions)
```sql
SELECT * FROM public.question_engine_backup
ORDER BY created_at DESC LIMIT 5;
```

## Content Queue (stalled content)
```sql
SELECT * FROM public.content_queue
ORDER BY updated_at DESC LIMIT 10;
```

## Common Gotchas
- `second_brain`: columns are `topic`/`category`/`content` (not `title`/`entry`)
- `monitoring_system_health`: columns are `id`/`check_name`/`status`/`details` (jsonb)/`checked_at` — NOT `system_name`/`value`/`threshold`/`message`
- `ecosystem_central`: NOT a separate schema — tables are in public schema
- `successbrian_os.outbox` and `agent_heartbeat`: do NOT exist in the altair DB
- `public.initiatives` and `public.goals`: do NOT EXIST in altair DB — SBOS graph data is managed externally (SBOS system, not direct SQL to altair)
- `public.brian_decisions`: owned by `postgres` user; SELECT denied for `successbrian`. Need elevated access or alternative lookup path (e.g., `public.agent_dreams` or `public.fleet_knowledge` may contain decision-related data)
- **Schema drift is continuous**: Always verify with `\d tablename` before querying — confirmed Sep 2026 that tables can disappear or change ownership between sessions
