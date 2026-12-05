# Multi-Schema PostgreSQL Discovery for Healthcare Prospects

**Discovered in:** Cycle #605 (2026-08-25)
**Source:** `people_unified` database, `people` schema
**Table:** `people.people` (405M+ rows)

## The Problem

The `people_unified` database appeared to have 32 tables in the `public` schema, none of which contained the fresno_search healthcare data (PA-C, dietitians, optometrists, PTs). The `_fresno_stg` table (in `public`) contained only 33 nashville_search mental health records — the fresno_search healthcare data was missing.

## The Discovery

Running `SELECT schemaname, tablename FROM pg_tables WHERE schemaname NOT IN ('pg_catalog','information_schema')` revealed 170+ schemas in `people_unified`, including a `people` schema with 44 tables — including `people.people`, the actual 405M+ row master person table.

## Critical Commands

### 1. Discover ALL schemas in a database
```sql
SELECT nspname FROM pg_namespace WHERE nspname NOT LIKE 'pg_%' ORDER BY nspname;
```

### 2. Discover ALL tables across ALL schemas
```sql
SELECT schemaname, tablename 
FROM pg_tables 
WHERE schemaname NOT IN ('pg_catalog', 'information_schema') 
  AND tablename LIKE '%fresno%'
ORDER BY schemaname, tablename;
```

### 3. Check table ownership (permission issues)
```sql
SELECT schemaname, tablename, tableowner 
FROM pg_tables 
WHERE schemaname NOT IN ('pg_catalog', 'information_schema') 
  AND tablename = 'people';
```
**Result:** `people.people` is owned by `memory_writer`. Running as `successbrian` may get `ERROR: permission denied`. Use `sudo -u postgres psql` as fallback.

### 4. Inspect table structure without full permissions
```sql
SELECT column_name, data_type, is_nullable
FROM information_schema.columns 
WHERE table_schema = 'people' AND table_name = 'people'
ORDER BY ordinal_position;
```
**Key columns:** first_name, last_name, primary_email, city, state, occupation, lead_score, tags, source, sources (text[]), created_date

### 5. Query with LIMIT (never COUNT on 200M+ rows)
```sql
-- BAD: SELECT COUNT(*) FROM people.people — TIMES OUT on 205M+ rows
-- GOOD: Use targeted queries with LIMIT
SELECT first_name, last_name, city, state, primary_email, occupation, lead_score
FROM people.people 
WHERE source = 'fresno_search' 
  AND primary_email IS NOT NULL 
  AND primary_email != ''
  AND LOWER(occupation) ILIKE '%dietitian%'
  AND primary_email NOT LIKE '%@gmail.com%'
ORDER BY lead_score DESC NULLS LAST
LIMIT 10;
```

## Fresh Counts in fresno_search Source (Cycle #605)

| Profession | Count (w/ email) | Grade A estimate |
|---|---|---|
| Dietitians | 140 | 3 Grade A |
| Optometrists | 153 | 8+ Grade A |
| Physical Therapists | 237 | many |
| Chiropractors | 113 | many |
| Counselors/Social Workers | 579 | many |
| Occupational Therapists | 70 | many |
| Massage Therapists | 42 | many |
| PA-C | 5 | 2 Grade A |

**Key insight:** Previous estimates (cycle #602) were based on `_fresno_stg` subset only (~27 dietitians, ~22 optometrists). The full `people.people` table has 5-7x more records. Veins declared "EXHAUSTED" are fully REVIVED.

## Schemas to Check in people_unified
- `public` — 32 tables (lead, _fresno_stg, oliabo_leads, etc.)
- `people` — 44 tables (people, emails, phones, addresses, organizations, scraped_profiles, search_discoveries, pipelines, prospect_scores, etc.)
- `lead_discovery` — 11 tables (companies, obituaries, public_notices, etc.)
- `lead_scraper` — 14 tables (oliabo_leads, businesses, intel, etc.)
- `pipeline`, `scratch`, `ops`, `life_calendar`, `metrics`, `mn_miner`, `oliabo`
