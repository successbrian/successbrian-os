# Knowledge Bridge Schemas — Cross-Database Reference

**WARNING**: `knowledge_bridge` has DIFFERENT schemas in 3 locations. Using wrong columns wastes 3+ round-trips.

## Schema 1: `altair.public.monitoring_system_health` (health check logging)

| Column | Type | Notes |
|--------|------|-------|
| id | integer | PK, nextval |
| check_name | varchar(100) | NOT NULL — e.g. 'daily_pipeline_health_check_20260917' |
| status | varchar(20) | NOT NULL — 'OK', 'WARNING', 'CRITICAL' |
| details | jsonb | NOT NULL — structured check details |
| checked_at | timestamptz | DEFAULT now() |

**Insert template:**
```sql
INSERT INTO public.monitoring_system_health (check_name, status, details, checked_at)
VALUES ('check-label', 'CRITICAL', '{"key":"value"}'::jsonb, NOW());
```

## Schema 2: `altair.public.knowledge_bridge` (A2A messaging)

Cross-agent messages. SOUL mandates target='all' or target=agent for broadcasts/escalations.

| Column | Type | Notes |
|--------|------|-------|
| id | integer | PK, nextval |
| target | text | NOT NULL — 'all', 'meghan-alpha', etc. |
| source | text | NOT NULL — sender agent name |
| message | text | NOT NULL — the message body |
| created_at | timestamptz | DEFAULT now() |
| resolved_at | timestamptz | |
| resolved_by | text | |

**Insert template (escalation):**
```sql
INSERT INTO public.knowledge_bridge (target, source, message, created_at)
VALUES ('meghan-alpha', 'altair', 'Escalation body text', NOW());

INSERT INTO public.knowledge_bridge (target, source, message, created_at)
VALUES ('all', 'altair', 'Broadcast summary', NOW());
```

**DO NOT use**: sender, subject, body, urgency, read_at — these belong to other schemas.

## Schema 3: `ecosystem_central.public.knowledge_bridge` (fleet messaging)

Fleet-wide agent communication with urgency levels and read tracking.

| Column | Type | Notes |
|--------|------|-------|
| id | integer | PK |
| source_agent | varchar(100) | sender agent |
| target_agent | varchar(100) | recipient ('all' for broadcast) |
| message | text | body |
| urgency | varchar(20) | constrained to `routine`, `important`, or `critical` |
| created_at | timestamptz | |
| read_at | timestamptz | |
| read_count | integer | DEFAULT 0 |
| last_read_by | text | |

**Verified constraint:** `knowledge_bridge_urgency_check` is `CHECK ((urgency = ANY (ARRAY['routine'::text, 'important'::text, 'critical'::text])))`. Do not use `info`, `low`, or `normal`; those values fail the check constraint.

## Schema 4: `ecosystem_central.altair.knowledge_bridge (legacy per quickref)

Columns: id, sender, target, subject, body, urgency, created_at, read_at. The same `routine` / `important` / `critical` urgency constraint applies.

## Quick Rule

- **Health check logging** → `altair.public.monitoring_system_health` (check_name, status, details jsonb)
- **A2A escalation in altair** → `altair.public.knowledge_bridge` (target, source, message)
- **Fleet broadcast in ecosystem_central** → `ecosystem_central.public.knowledge_bridge` (source_agent, target_agent, message, urgency)
- **Always run `\d database.schema.table` before writing** — column names differ across databases even when table names match.
