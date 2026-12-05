# Schema Routing Cheat Sheet

## Critical Schema Reality — Nov 12 2026

### second_brain table
WRONG: `public.second_brain` → ERROR: relation does not exist
RIGHT: `altair.second_brain` — this is the ACTIVE second_brain table

Always verify:
```sql
SELECT table_schema, table_name FROM information_schema.tables WHERE table_name='second_brain' ORDER BY table_schema;
```

### people_people table — TWO DIFFERENT SCHEMAS

**ecosystem_central.public.people_people** (36 rows)
- Columns: person_id (uuid), organization_id, first_name, last_name, handle_or_nickname, email, phone, is_primary_contact, notes, created_at, occupation
- HAS contact fields (email, phone, occupation)

**people_unified.public.people_people** (47 rows)
- Columns: id, first_name, last_name, full_name, city, state, created_at
- NO contact fields (no email, phone, address, occupation)

Same table name, different schema, different database. Always specify database + schema.

### knowledge_bridge — confirmed columns
`public.knowledge_bridge` columns: id, source_agent, target_agent, message, urgency, created_at, read_at, read_count, last_read_by
- Column is `target_agent` NOT `target`
- Exists in multiple schemas — filter by `table_schema='public'` when querying

### enrichment_throughput_history
- Location: `successbrian_os.enrichment_throughput_history`
- Columns: id, checked_at, records_enriched, emails_added, phones_added, addresses_canonicalized, quality_pass_rate, missing_email, missing_phone, missing_address, missing_occupation, queue_depth, blockers, source

### altair schema contains 100+ tables
Second_brain, agent_dreams, knowledge_bridge, issues, recheck_registry, research_insights, gpu_specs, etc. — all in `altair`, NOT `public`.

### qwen_task_queue
- Location: `successbrian_os.qwen_task_queue`
- NO `task_type` column — use `status` and `qwen_category`
- Enrichment tasks use `qwen_category` field

## Verification Pattern (Nov 12 2026 — mandatory)

```sql
-- Before ANY query, verify schema:
SELECT table_schema, table_name FROM information_schema.tables 
WHERE table_name IN ('second_brain', 'people_people', 'knowledge_bridge') 
ORDER BY table_schema, table_name;
```

Never trust table names across databases without verifying the schema first.