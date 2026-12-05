# Cycle #740: people.people Table Rediscovered

## Critical Correction
The `people.people` table **DOES EXIST** in `people_unified` database. It has ~209M rows. All prior cycles (up to #739) incorrectly recorded it as non-existent.

**Schema (verified Cycle #740):**
```sql
people.people (
  id              integer,
  first_name      text,
  last_name       text,
  occupation      text,        -- NOT "title" — this is the profession field
  city            text,
  state           text,
  source          text,
  sources         text[],      -- array column
  tags            text[],      -- array column  
  primary_email   text,
  extra_data      text,
  created_date    timestamp,
  ...
)
```

## people.people Query Patterns (Cycle #740)

### Basic occupation query (verified working):
```sql
psql -d people_unified -c "SELECT id, first_name, last_name, occupation, city, state FROM people.people WHERE occupation ILIKE '%REALTOR%' LIMIT 5;"
```

### Exclude already-prospected rows (avoid gotbackup_prospecting tag):
```sql
SELECT id, first_name, last_name, occupation, city, state
FROM people.people
WHERE occupation ILIKE '%NURSE PRACTITIONER%'
  AND first_name != ''
  AND last_name != ''
  AND NOT (sources @> ARRAY['gotbackup_prospecting'])
  AND NOT (tags @> ARRAY['gotbackup_prospecting'])
ORDER BY id DESC
LIMIT 8;
```

### High-Value Profession Keywords for Got Backup:
| Keyword | Target Profession | Notes |
|---------|-----------------|-------|
| `NURSE PRACTITIONER` | Nurse Practitioners | CA Central Valley rich vein |
| `REALTOR` | Real Estate Agents | Many without city/state data |
| `PASTOR` | Pastors/Ministers | Minneapolis MN has active records |
| `TEACHER` | Teachers | Includes yoga/wellness instructors |
| `PHYSICAL THERAPIST` | PTs | HIPAA-relevant, CA Central Valley |
| `THERAPIST` | Therapists | Mental health professionals |

### Known False Positives (occupation noise):
- `NURSERY` → horticulture, not nursing
- `RN` in full company name → SBC/RBell companies
- `SCHOOL`, `UNIVERSITY`, `COLLEGE` in occupation → educational institutions, not teachers
- `NURSE` alone → too broad, many false positives

### Verified Real Queries (Cycle #740):
```sql
-- NPs in CA Central Valley (verified clean)
SELECT id, first_name, last_name, occupation, city, state
FROM people.people
WHERE occupation ILIKE '%NURSE PRACTITIONER%'
  AND first_name != '' AND last_name != ''
  AND NOT (sources @> ARRAY['gotbackup_prospecting'])
ORDER BY id DESC LIMIT 8;

-- Pastors in MN (verified clean)
SELECT id, first_name, last_name, occupation, city, state
FROM people.people
WHERE occupation ILIKE '%PASTOR%'
  AND first_name != '' AND last_name != ''
  AND NOT (sources @> ARRAY['gotbackup_prospecting'])
ORDER BY id DESC LIMIT 8;

-- Physical therapists in CA (verified clean)
SELECT id, first_name, last_name, occupation, city, state
FROM people.people
WHERE occupation ILIKE '%PHYSICAL THERAPIST%'
  AND first_name != '' AND last_name != ''
  AND NOT (sources @> ARRAY['gotbackup_prospecting'])
ORDER BY id DESC LIMIT 5;
```

## Database Connection Notes
- From cron/altair context: `psql -d people_unified` works (no -U needed when OS user matches DB user)
- Hostname `localhost` works from cron environment
- ILIKE queries on 209M row table can be SLOW — some timeout at 720s
- Add `first_name != '' AND last_name != ''` filter to reduce result set and speed queries

## Tag/Sources Exclusion Pattern
Use PostgreSQL array `@>` operator to exclude already-prospected rows:
```sql
NOT (sources @> ARRAY['gotbackup_prospecting'])
NOT (tags @> ARRAY['gotbackup_prospecting'])
```

## Lead Entry Format (Cycle #740)
Current format uses 4-pipe prefix:
```
|||| {id} | **{first_name} {last_name}** | {profession} | {city}, {state} | {reason} | source
```

10 new prospects added Cycle #740 (Thomas Warner NP, Cristal Grijalva NP, etc.)
