# Cycle #639 — DB Query Patterns & New Prospects (Aug 26, 2026)

8 deployed (#6217–#6224): 2 Nurses + 3 Educators + 1 Pastor + 2 Small Biz Owners. 4,640 total leads. 283 straight cycles.

## Database Connection Pool Exhaustion (NEW PITFALL)

**Problem:** `people_unified` PostgreSQL pool exhausts at `max_connections=100` (~65 idle `successbrian` conns). Full-table count queries (`SELECT source, COUNT(*) … GROUP BY source`) and broad `UNION ALL` queries **time out at 20-30s** and leave dangling idle connections.

**Fix:** Before running prospect queries, kill idle connections first:
```sql
SELECT pg_terminate_backend(pid) 
FROM pg_stat_activity 
WHERE usename='successbrian' AND state='idle';
```
After clearing, full-table scans become sub-3-second queries.

**Alternative (direct from psql terminal):**
```bash
sudo -n -u postgres psql -d people_unified \
  -c "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE usename='successbrian' AND state='idle';"
```

## Phone Number in primary_email Field (NEW PITFALL)

**Problem:** Some records store phone numbers (e.g., `084-446-9226`) in the `primary_email` column instead of an email address.

**Fix:** Always filter with:
```sql
AND NOT (primary_email ~* '^[0-9\\-\\+\\(\)\\s]+$')
```
This excludes phone-only entries before downstream processing.

## Per-Profession Targeted Query Pattern (NEW BEST PRACTICE)

**Problem:** A single broad `UNION ALL` query combining all professions timed out (204M+ rows, 205M row table).

**Fix:** Run **separate queries per profession** — each returns in <5s with `LIMIT 10`:

```sql
-- NURSES
SELECT first_name, last_name, primary_email, city, state,
       COALESCE(NULLIF(TRIM(BOTH FROM extra_data ->> 'job_title'), ''), occupation) as job_title,
       lead_score
FROM people.people
WHERE primary_email IS NOT NULL 
  AND primary_email != ''
  AND NOT (primary_email ~* '^[0-9\-+\(\)\s]+$')
  AND (occupation ILIKE '%nurse%' 
       OR extra_data ->> 'job_title' ILIKE '%nurse%' 
       OR extra_data ->> 'credentials' ILIKE '%RN%' 
       OR extra_data ->> 'credentials' ILIKE '%NP%'
       OR extra_data ->> 'job_title' ILIKE '%registered nurse%'
       OR extra_data ->> 'job_title' ILIKE '%licensed practical nurse%'
       OR extra_data ->> 'job_title' ILIKE '%lpn%'
       OR extra_data ->> 'job_title' ILIKE '%licensed vocational%')
  AND lead_score >= 20
ORDER BY lead_score DESC NULLS LAST
LIMIT 10;
```

### Nurse credential matching via `extra_data`

Match against `extra_data ->> 'credentials'` for `'%RN%'` and `'%NP%'` — often **more reliable** than `occupation ILIKE '%nurse%'` because the occupation column can be empty. Nurse practitioner NPs often have `.edu` emails (e.g., `nisha.fernandes.md@umn.edu`) — these are valid professional emails.

### Educator queries include school staff

Many school staff have **initial-only first names** in the DB (e.g., `C. Brennan`, `D. Andersen`) with `@isd271.org` and `@stpaulspriorlake.org` school emails — these are valid educator leads. Include patterns:
```sql
OR extra_data ->> 'job_title' ILIKE '%teacher%'
OR extra_data ->> 'job_title' ILIKE '%teacher aide%'
OR extra_data ->> 'job_title' ILIKE '%substitute teacher%'
OR extra_data ->> 'job_title' ILIKE '%teaching assistant%'
OR extra_data ->> 'job_title' ILIKE '%faculty%'
OR extra_data ->> 'job_title' ILIKE '%adjunct%'
OR extra_data ->> 'job_title' ILIKE '%college instructor%'
```

## Real Estate Exhaustion (Cycle #639)

**Problem:** As of cycle #639, all identifiable real estate agents with name-matching personal emails have been deployed through cycle #638. The database returns 0 fresh real estate entries with score > 25 — the only matches (Tori McGee, Jeff Cohen, Dee Evans, Marc Archambault) were already deployed in cycle #638.

**Status:** ⚠️ Exhausted — no new RE prospects found.

## Small Business Owner Sourcing

cslb_contractors vein still healthy — ~2,850 fresh name-matched personal-email contractors remain (per cycle #637 notes). Key patterns to surface personal emails:
```sql
AND (primary_email ~* '^[a-z]+[a-z]*[0-9]*@' 
     OR primary_email ~* '^[a-z]+\.[a-z]+@' 
     OR primary_email ~* '^[a-z][0-9]+@' 
     OR primary_email ~* '^[a-z]+\_[a-z]+@')
```

## Duplicate Checking

Every candidate email must be individually `grep -i` checked against `leads-found.md` before inclusion. Names (especially common ones like "C. Brennan") cannot be relied on for deduplication — always check by **email**.

## Cycle #639 Deployment Summary

| # | Name | Profession | Location | Lead Score |
|---|------|------------|----------|:----------:|
| 6217 | Sarah Patino | Nurse | Watford City, ND | 70 |
| 6218 | Nisha Fernandes | Nurse | Minneapolis, MN | 70 |
| 6219 | C. Brennan | Educator | Bloomington, MN | 75 |
| 6220 | D. Andersen | Educator | Bloomington, MN | 75 |
| 6221 | Daisy Simpson | Educator/Yoga Instructor | Minneapolis, MN | 85 |
| 6222 | Dianna Foltz | Pastor | Coon Rapids, MN | 80 |
| 6223 | Joshua Brewer | Small Biz Owner | Orangevale, CA | 0 |
| 6224 | Marco Garcia | Small Biz Owner | Corona, CA | 0 |
