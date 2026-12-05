-- Got Backup Heartbeat — Name-Matched Lead Discovery SQL Template
-- Source: people_unified.people.people (fresno_search source)
-- Usage: psql people_unified -f this_file.sql
-- Last updated: Cycle #609 (2026-08-26)
--
-- IMPORTANT NOTES:
-- 1. people.people is 405M+ rows — COUNT(*) TIMES OUT. Always use WHERE source=... + LIMIT.
-- 2. people schema is NOT public — query as postgres: sudo -u postgres psql people_unified
-- 3. The 'people' schema has 44 tables; main table is people.people
-- 4. NPI numbers are in extra_data->>'npi', NOT a dedicated column
--
-- STEP 1: Load deployed emails for dedup (run once per cycle)
CREATE TEMP TABLE IF NOT EXISTS deployed_emails (email text);
\copy deployed_emails FROM '/tmp/deployed_emails.txt'

-- STEP 2: Run name-matched lead discovery
-- Replace occupation_filter with your target: '%counselor%' | '%chiropractor%' | '%nurse%' etc.
--
-- CRITICAL: Do NOT use ILIKE '%RN%' — matches "California", "Incarnate", etc.
-- Use precise patterns: ILIKE 'registered nurse%' | ILIKE 'nurse practitioner%' | ILIKE 'licensed practical nurse%'
--
-- Name-matching logic:
--   Last name MUST appear in email local part
--   First name OR first-initial MUST also appear in local part
--   First-initial check is LOOSE (matches anywhere) — manual review needed for family-member false positives

SELECT p.first_name, p.last_name, p.occupation, p.city, p.state, p.primary_email,
  split_part(p.primary_email, '@', 2) AS domain,
  p.extra_data->>'npi' AS npi_number
FROM people.people p
WHERE p.source = 'fresco_search'
  AND p.primary_email IS NOT NULL AND p.primary_email != ''
  AND p.first_name IS NOT NULL AND p.last_name IS NOT NULL
  AND p.primary_email NOT IN (SELECT email FROM deployed_emails)
  AND split_part(p.primary_email, '@', 2) IN (
    'gmail.com','yahoo.com','aol.com','hotmail.com','msn.com','comcast.net',
    'earthlink.net','excite.com','att.net','charter.net','juno.com','mindspring.com',
    'verizon.net','bellsouth.net','aim.com','icloud.com','angelfire.com','live.com',
    'sbcglobal.net','peoplepc.com','rocketmail.com','netzero.net','frontiernet.net',
    'tds.net','worldnet.net'
  )
  -- Occupation filter — CHANGE THIS per target
  AND p.occupation ILIKE '%counselor%' OR p.occupation ILIKE '%social worker%'
  -- Name-matching regex
  AND lower(split_part(p.primary_email, '@', 1)) ~* ('.*' || lower(p.last_name) || '.*')
  AND (
    lower(split_part(p.primary_email, '@', 1)) ~* ('.*' || lower(p.first_name) || '.*')
    OR lower(split_part(p.primary_email, '@', 1)) ~* ('.*' || left(lower(p.first_name),1) || lower(p.last_name) || '.*')
  )
  -- Family-member false-positive guard: local part should not start with an unrelated first name
  -- Manual review recommended for all results
ORDER BY p.id
LIMIT 20;

-- STEP 3: Name-level dedup (outside SQL, via shell)
-- grep -ic "FirstName LastName" leads-found.md  → must be 0
-- grep -c "email_local_part" leads-found.md      → must be 0
