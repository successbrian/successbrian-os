# Cross-Database FK Audit (Jun 28, 2026 Session)

## Problem Detected
Multiple tables named `people_unified` across different schemas/databases caused agent confusion:
- `people_unified.people.people` (canonical) - 19.5M rows
- `ecosystem_central.lead_scraper.people_unified` (legacy/staging) - 14K rows  
- `leads_db.public.people_pool` (separate lead pool) - 50K rows

## FK Constraint Audit Queries

```sql
-- Find all tables named 'tasks' with FK constraints
SELECT conname, pg_get_constraintdef(oid), confrelid::regclass
FROM pg_constraint
WHERE conrelid = 'schema.table'::regclass;

-- Check FKs referencing specific tables
SELECT con.conname, conconrelid::regclass as source_table, confrelid::regclass as target_table
FROM pg_constraint con
WHERE confrelid::regclass::text LIKE '%people_unified%';
```

## Resolution Actions Taken

1. **Migrated legacy data**: 14K records from `ecosystem_central.lead_scraper.people_unified` → `people_unified.people.people`
2. **Dropped legacy tables**:
   - `ecosystem_central.pipeline.tasks` (empty)
   - `ecosystem_central.lead_scraper.people_unified` (now migrated)
3. **Verified correct FK**: `people_unified.people.tasks` correctly references `people.people(id)`