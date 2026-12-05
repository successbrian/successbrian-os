# Post-Consolidation Cleanup Checklist

**When:** After completing a database migration to `people_unified`, before declaring "all done"

**Goal:** Remove empty tables, drop migrated tables, rewire scripts, and verify no dangling references.

---

## Step 1 — Identify Tables to Drop

### Empty Tables (0 rows)
```sql
SELECT schemaname || '.' || tablename as table_name
FROM pg_tables 
WHERE (SELECT reltuples::bigint FROM pg_class WHERE oid = (schemaname||'.'||tablename)::regclass) = 0
  AND schemaname NOT IN ('pg_catalog', 'information_schema')
ORDER BY schemaname, tablename;
```

### Migrated Tables (already copied to target)
Check your migration logs or tracking table. Tables with `matched_person_id > 0` for all records are candidates.

**Common candidates (Jun 2026):**
- `ecosystem_central.pipeline.tasks` — often empty staging
- `ecosystem_central.lead_scraper.people_unified` — migrated to `people_unified.people.people`
- `people.people_clean` — migrated to `people_unified.people.people`
- `people.people_join_edina_snapshot` — migrated to `people_unified.people.people`

---

## Step 2 — Check Dependencies Before Dropping

### Views that reference the table
```sql
SELECT viewname, definition 
FROM pg_views 
WHERE schemaname = 'people' 
  AND definition ILIKE '%people_clean%';
```

### Foreign keys (may block DROP)
```sql
SELECT con.conname, con.confrelid::regclass as foreign_table
FROM pg_constraint con
JOIN pg_class c ON con.conrelid = c.oid
WHERE con.confrelid = 'schema.table'::regclass;
```

---

## Step 3 — Drop Strategy

### Order matters: Drop views before tables
```sql
DROP VIEW IF EXISTS schema.view_name CASCADE;
```

### Tables with dependencies: use CASCADE
```sql
DROP TABLE IF EXISTS schema.table_name CASCADE;
```

### CASCADE removes dependent indexes automatically
No need to manually drop `idx_people_clean_*` indexes — CASCADE handles them.

---

## Step 4 — Verify No Code References

```bash
grep -rn "old_table_name|old_schema" /home/successbrian/.hermes/profiles/ \
  --include="*.py" --include="*.sh" 2>/dev/null | grep -v ".pyc"
```

If hits found:
1. Check if it's in an obsoleted script
2. If active, rewire to use `people_unified.people.table_name`

---

## Step 5 — Verify Data Is Where It Should Be

### Check migrated records exist in target
```sql
-- For tagged records (e.g., Edina prospects)
SELECT COUNT(*) FROM people_unified.people.people 
WHERE 'geo:edina_25mi' = ANY(tags);
```

### Verify script queries the correct table
```bash
grep "FROM people.people" /home/successbrian/.hermes/profiles/*/scripts/*.py
```

---

## Step 6 — Confirm Zero Dependencies

```sql
SELECT COUNT(*) 
FROM pg_depend d 
JOIN pg_class c ON d.objid = c.oid 
WHERE d.refobjid = 'schema.table_name'::regclass::oid;
```

If count is 0, the table is truly gone and unreferenced.

---

## Production Example (Jun 26, 2026)

**Tables dropped:**
- `ecosystem_central.pipeline.tasks` (empty)
- `ecosystem_central.lead_scraper.people_unified` (migrated 14K records)
- `people.people_clean` (migrated 1.14M records) 
- `people.people_view` (view depending on people_clean)
- `people.people_mn_realtors` (empty)
- `people.people_join_edina_snapshot` (migrated 263 records)

**Result:**
- `people_unified.people.people`: 198,400,870 records
- Edina prospects preserved: 197,622 records with `geo:edina_25mi` tag
- No code references to old tables remain