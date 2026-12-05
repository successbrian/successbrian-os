# Lumping Diagnosis + Address Re-link Recipe

## Diagnostic SQL (read-only)

Addresses-per-person distribution (fat tail = lumping):
```sql
SELECT CASE WHEN cnt=1 THEN '1' WHEN cnt<=5 THEN '2-5' WHEN cnt<=20 THEN '6-20'
            WHEN cnt<=50 THEN '21-50' WHEN cnt<=100 THEN '51-100' ELSE '100+' END bucket,
       count(*) people, sum(cnt) address_rows
FROM (SELECT person_id, count(*) cnt FROM people.addresses GROUP BY person_id) x
GROUP BY bucket ORDER BY min(cnt);
```

True distinct people hidden in the address table (name+city+state):
```sql
SELECT count(*) FROM (
  SELECT lower(trim(p.first_name||' '||p.last_name)) nm,
         lower(trim(a.city)) city, lower(trim(a.state)) st
  FROM people.addresses a JOIN people.people p ON p.id=a.person_id
  GROUP BY 1,2,3
) x;
```

Split vs merge scope:
```sql
-- SPLIT: people whose addresses span >1 city+state
SELECT count(*) FROM (
  SELECT a.person_id
  FROM people.addresses a JOIN people.people p ON p.id=a.person_id
  GROUP BY a.person_id
  HAVING count(DISTINCT lower(trim(p.first_name||' '||p.last_name))||'|'||lower(trim(a.city))||'|'||lower(trim(a.state))) > 1
) x;

-- MERGE: identity groups spread across >1 person_id
SELECT count(*) FROM (
  SELECT lower(trim(p.first_name||' '||p.last_name))||'|'||lower(trim(a.city))||'|'||lower(trim(a.state)) k
  FROM people.addresses a JOIN people.people p ON p.id=a.person_id
  GROUP BY 1 HAVING count(DISTINCT a.person_id) > 1
) x;
```

Residual ambiguity check (same name + same city, multiple zips = likely different people):
```sql
SELECT city, state, count(*) addrs, count(DISTINCT zip) zips
FROM people.addresses WHERE person_id=<pid>
GROUP BY city, state HAVING count(*) >= 2 ORDER BY addrs DESC;
```

## Re-link recipe (single atomic transaction, run via `sudo -u postgres`)

```sql
BEGIN;

-- 1. Backup old links (reversible)
DROP TABLE IF EXISTS people.addresses_relink_backup;
CREATE TABLE people.addresses_relink_backup AS
  SELECT id AS address_id, person_id AS old_person_id FROM people.addresses;

-- 2. Create one person per (name, city, state) group, tagged for rollback
INSERT INTO people.people (first_name, last_name, city, state, source, status, created_date, extra_data)
SELECT min(p.first_name), min(p.last_name), min(a.city), min(a.state),
       'address_reclaim', 'new', NOW(),
       jsonb_build_object('addr_relink_key',
          lower(trim(min(p.first_name))) || '|' || lower(trim(min(p.last_name))) || '|' ||
          lower(trim(min(a.city))) || '|' || lower(trim(min(a.state))))
FROM people.addresses a JOIN people.people p ON p.id = a.person_id
GROUP BY lower(trim(p.first_name)), lower(trim(p.last_name)), lower(trim(a.city)), lower(trim(a.state));

-- 3. Dedup BEFORE reassign (avoids idx_addresses_unique collision)
DELETE FROM people.addresses a
USING (
  SELECT id FROM (
    SELECT a.id, ROW_NUMBER() OVER (
      PARTITION BY lower(trim(p.first_name)), lower(trim(p.last_name)), a.city, a.state, a.street
      ORDER BY a.id) AS rn
    FROM people.addresses a JOIN people.people p ON p.id = a.person_id
    WHERE a.street IS NOT NULL AND a.city IS NOT NULL
  ) t WHERE t.rn > 1
) d WHERE a.id = d.id;

-- 4. Reassign
CREATE TEMP TABLE _relink_map AS
  SELECT id AS new_person_id, extra_data->>'addr_relink_key' AS key
  FROM people.people WHERE source='address_reclaim';
CREATE INDEX ON _relink_map(key);
UPDATE people.addresses a
SET person_id = m.new_person_id
FROM people.people p, _relink_map m
WHERE a.person_id = p.id
  AND m.key = lower(trim(p.first_name)) || '|' || lower(trim(p.last_name)) || '|' ||
               lower(trim(a.city)) || '|' || lower(trim(a.state));

COMMIT;
```

Rollback:
```sql
UPDATE people.addresses a SET person_id = b.old_person_id
FROM people.addresses_relink_backup b WHERE a.id = b.address_id;
DELETE FROM people.people WHERE source='address_reclaim';
```

## Safe verification technique
Before committing the full write, run the create + dedup + reassign logic against a
3-person sample inside `BEGIN ... ROLLBACK` and assert:
`created == distinct_groups` and `reassigned == sample_addresses`.
Confirms the logic without touching production.

## External data source notes
- **openFEC** (free): `https://api.open.fec.gov/v1/schedules/schedule_a/` with
  `contributor_name` + `contributor_city` + `contributor_state` + `is_individual=true`.
  Demo key `DEMO_KEY` works but is slow/rate-limited; register a free key for
  production. Returns `contributor_employer`, `contributor_occupation`,
  `contribution_receipt_amount`, `contribution_receipt_date`, `committee_name`.
  Narrow queries (name+city+state) return fast; broad name-only queries 504.
- **Property data** (owner / beds / baths / owner-occupied): county assessor tax rolls
  are public per-county (free); national coverage via Regrid (free tier) or
  ATTOM/CoreLogic (paid). Derive the wealth signal:
  `owner_occupied = (owner mailing_address == site address)`.
