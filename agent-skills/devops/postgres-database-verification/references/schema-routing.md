# Schema Routing Reference

**Last verified: 2026-11-19**

CRITICAL: Tables in this ecosystem live in DIFFERENT schemas per database. Always verify with `\d schema.table` before querying.

## Database → Schema Mapping

### ecosystem_central
- **altair.** schema: 100+ tables including `second_brain`, `knowledge_bridge`, `agent_dreams`, `issues`, `recheck_registry`, `research_insights`, `enrichment_throughput_history`, `v4pro_balance_history`, `sbos_goals`, `sbos_projects`, `tasks`, `agents`, etc.
- **public.** schema: `knowledge_bridge` (different schema, different columns than altair.knowledge_bridge), `second_brain_merged_archive_20261108`
- **Other custom schemas**: atlas, bus, business_core, calendar, campaignsdesk, daily_research, dealsdesk, ecosystem_intel, enrichment, intel, lead_scraper, life_calendar, life_ops, meghan, oliabo, oliabo_lead, outreach, pipeline, quora_ops, successbrian_os, telemetry, tradesdesk, verify_schema

### people_unified
- **public.** schema: `people` (the people table, 47 columns, 211M rows), `second_brain`, `knowledge_bridge`
- Note: `people_unified.people` IS the table name (schema.table.table), not `people_unified.people_people`

### leads_db
- **altair.** schema: `second_brain` exists here too

## Common Column Mismatches

### knowledge_bridge
| Database | Schema | Columns |
|----------|--------|---------|
| ecosystem_central | altair | sender (text), target (text), subject (text), body (text), urgency (text), created_at, read_at |
| ecosystem_central | public | id, source_agent, target_agent, message, urgency, created_at, read_at, read_count, last_read_by |
| people_unified | public | Same as ecosystem_central.public |

### second_brain
| Database | Schema | Key Columns |
|----------|--------|-------------|
| ecosystem_central | altair | topic, category, content, confidence, source, verification, confirmed_at, expires_at, session_id, tags, allm_pointer, allm_last_checked_at, allm_pointer_status |
| leads_db | altair | Same columns |
| people_unified | public | Same columns |

### people table
| Database | Schema | Correct Name | Notes |
|----------|--------|--------------|-------|
| people_unified | public | `people.people` | 47 cols, 211M rows. Use `primary_email`, `whatsapp`, `occupation`, `enrichment_state`. NO 'phone' or 'email' columns. NO address columns. |
| ecosystem_central | altair | N/A | Different table structure |

## Verification Pattern

```sql
-- Always run BEFORE querying a table you're unsure about:
\d schema.table_name

-- If that fails, list all tables:
SELECT schemaname, tablename FROM pg_tables WHERE tablename LIKE '%second_brain%' OR tablename LIKE '%knowledge_bridge%';

-- Check schemas in current DB:
SELECT schema_name FROM information_schema.schemata WHERE schema_name NOT IN ('pg_catalog', 'information_schema', 'public') ORDER BY schema_name;
```

## Pitfalls from Past Sessions

1. **Dream #205 (Sep 16)**: Claimed "use public.*" — was based on partial schema check, WRONG for ecosystem_central
2. **Nov 14 correction**: Went wrong way, claimed `public.people_people` — actual table is `people_unified.people.people`
3. **Multi-schema knowledge_bridge**: Querying without `table_schema='public'` filter returns DUPLICATED column names
4. **p sql -c quoting**: Never use `psql -c "..."` with apostrophes/parentheses/multi-line SQL. Use temp file pattern: write SQL to `/tmp/query.sql`, then `psql -f /tmp/query.sql`
