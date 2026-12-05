# Session 2026-09-19 Knowledge Bridge and Agent Dreams Schema Verification

Verified actual column names and types for write-back targets during second-brain session.

## public.knowledge_bridge (ecosystem_central database)
```sql
SELECT column_name, data_type, is_nullable, column_default
FROM information_schema.columns
WHERE table_schema = 'public' 
AND table_name = 'knowledge_bridge'
ORDER BY ordinal_position;
```
Results (Sep 19 2026):
- id: integer, NO, nextval('knowledge_bridge_id_seq')
- source_agent: character varying(100), YES
- target_agent: character varying(100), YES  
- message: text, YES
- urgency: character varying(20), YES, 'normal'::character varying
- created_at: timestamp without time zone, YES, now()
- read_at: timestamp with time zone, YES
- read_count: integer, YES, 0
- last_read_by: text, YES

Correct INSERT format:
```sql
INSERT INTO public.knowledge_bridge 
(source_agent, target_agent, message, urgency, created_at)
VALUES 
('altair', 'all', 'DealsDesk canonical hash backfill cron run 2026-09-19 09:07 CDT: 0 listings processed, 0 unindexed of 40540 total. Caught-up state confirmed via DB ground truth (all-listing coverage 0 unindexed, parsed_at 0|NULL within 5 min). Summary log appended.', 'normal', now());
```

## public.agent_dreams (altair database)
```sql
SELECT column_name, data_type, is_nullable, column_default
FROM information_schema.columns
WHERE table_schema = 'public' 
AND table_name = 'agent_dreams'
ORDER BY ordinal_position;
```
Results (Sep 19 2026):
- id: integer, NO, nextval('agent_dreams_id_seq')
- agent: character varying(100), YES
- category: character varying(50), YES
- training_topic: character varying(200), YES
- title: character varying(200), YES
- content: text, NO
- key_findings: text, YES
- metadata: jsonb, YES
- created_at: timestamp without time zone, YES, now()

Critical notes:
- `metadata` MUST be valid JSON: `'{"run":"2026-09-19","time":"09:07"}'` (JSONB)
- `training_topic` is VARCHAR(200), NOT integer
- `key_findings` is TEXT, NOT JSONB
- NO `epoch`, `session_id`, or `tags` columns exist

Correct INSERT format:
```sql
INSERT INTO public.agent_dreams
(agent, category, training_topic, title, content, key_findings, metadata)
VALUES
('altair', 'system_state', 'dealsdesk-canonical-hash backfill', 'Cron-run dealsdesk-canonical-hash backfill', 'Cron-run dealsdesk-canonical-hash backfill 2026-09-19 ~09:07 CDT; 0 unindexed of 40540 total. Script stdout: caught-up pattern. DB verity: all-listing coverage 0 unindexed, parsed_at recent 0|NULL.', 'cron-2026-09-19 09:07', '{"run":"2026-09-19","time":"09:07"}');
```

## Lesson
Always verify live schema before INSERT. Never trust skill documentation or memory alone — column names and types can drift. The second-brain-write-patterns skill is authoritative but must be cross-checked with live `information_schema.columns` for critical writes. This session confirmed: knowledge_bridge.target_agent (not target), agent_dreams.metadata JSONB requirement.