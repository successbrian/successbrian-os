# Schema Routing Fix — Nov 17 2026

## CRITICAL: Query Routing for 211M+ people.people Table

### People Table Location
**Database:** `people_unified`, **Schema:** `people`, **Table:** `people.people`

NOT `public.people`, NOT `people_unified.people.people`, NOT `public.people_people`.

### Schema Discovery Procedure (Nov 17 2026)
When a table query fails with "relation does not exist", follow this diagnostic sequence:

1. **`SHOW search_path;`** — Shows what schemas PostgreSQL auto-searches. This session returned `$user, public, altair` — `people` schema was NOT on the path.
2. **`\dn`** — Lists all schemas with their owners. Found `people|successbrian`.
3. **`SELECT table_schema, table_name FROM information_schema.tables WHERE table_name = 'people' ORDER BY table_schema;`** — Returns `people|people`, confirming schema=`people`.
4. **`\d schema.table`** — Confirms the actual column list and types.

### Common Failures and Fixes
- `psql -d people_unified -c "SELECT ... FROM public.people"` → FAILS. Schema is `people`, not `public`.
- `psql -d people_unified -c "SELECT ... FROM successbrian.people"` → FAILS. Same issue.
- `psql -d people_unified -c "SELECT ... FROM people.people"` → WORKS.

### 211M+ Table Performance
COUNT(*) on people.people WILL TIMEOUT. Use pg_class/pg_stat_user_tables for estimates:
```sql
SELECT n_live_tup, n_dead_tup FROM pg_stat_user_tables WHERE relname = 'people';
```
This returned 218,643,780 live tuples, 0 dead tuples.

### Column Name Corrections (Nov 17 2026 confirmed)
- `address` — DOES NOT EXIST. Use separate table `people.addresses`.
- `updated_at` — DOES NOT EXIST. Use `created_date` for time-based filters.
- `primary_email` — Correct column for email (NOT `email`).
- `whatsapp` — Correct column for phone (NOT `phone`).
- `occupation` — EXISTS and is inline (text type).

### Second Brain Location
**Table:** `altair.second_brain` in `ecosystem_central` database.
NOT `public.second_brain` (does not exist).

### Knowledge Bridge Location  
**Table:** `public.knowledge_bridge` in `ecosystem_central` database.
Columns: id, source_agent, target_agent, message, urgency, created_at, read_at, read_count, last_read_by.
NOT `altair.knowledge_bridge`.

### Enrichment Pipeline State (Nov 17 2026 21:39 CDT)
- 218,643,780 total people records
- 1,630,630 at enrichment_state=none
- 152,416 at full, 135,262 email_only, 65,917 msv_only, 11,331 partial
- 1,995,556 with enrichment_state IS NOT NULL (total enriched)
- Last enrichment: 2026-11-13 20:26 CDT (4 days ago)
- V4 Pro: -0.01 USD, unavailable
- 22 MSV workers running but producing no output
- Pipeline COMPLETELY STALLED, 566+ consecutive zero-enrichment heartbeats
