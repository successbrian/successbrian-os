# Name-Only Identity Matching → Mass Lumping (2026-09-09)

## The bug

Identity was keyed on name alone. The canonical pattern
`SELECT id FROM people.people WHERE first_name=... AND last_name=... LIMIT 1`
merged every same-named person into one record. The old scraper stored person
data as name-keyed JSON arrays (`msv_addresses`, `msv_relatives`), and then
`migrate_all.py` blew those arrays out into `people.addresses` /
`people.personal_connections` keyed only to the name-matched person_id.

## Measured impact

- 1,119,595 address rows → only 38,827 distinct person_ids (avg ~29 addresses/person).
- ~824,310 distinct real people hiding in there by `name+city+state` — a **21× collapse**.
- 80% of address rows (896,811) sit on `msv%`-family people (avg 77.5 addresses/person).
- Worst sources: `frazer_cms_funeral` (136/person), `fec_donor` (126), `tracey_biller:hot_list` (74), `msv-relative:<name>` (70–80).
- `msv-relative:<parent>` source is a relic of a DELETED scraper version — not in current
  code, no git history, only surviving trace is `training_datasets/lead_scoring_val.json`.

## The chain (how one lump happened)

1. Old scraper: same-named people collapsed into one name-keyed record; addresses
   stored as a JSON array (`msv_addresses`).
2. `migrate_all.py`: `INSERT INTO people.addresses (person_id, address, source)
   VALUES (... 'msv')` matched old→new by name only, exploded the array, one row
   per entry, ALL on a single name-matched person_id.

## The fix

- Key identity on `LOWER(name) + city + state` (+ zip when present), never name alone.
- Re-link, don't re-scrape: the addresses themselves are intact (street/city/state/zip
  preserved) — only the person link is wrong. Splitting the lumped ids back by
  name+city+state recovers the structure.
- Rich identity fields (employer, occupation, contribution date) are IRREVOCABLY LOST
  by lumping — only recoverable by re-scraping a still-public source (e.g. FEC).
- For a lumped public source, create one task per distinct `(name, city, state)` and
  carry the identity in `prompt_data`. FEC example that worked:
  `task_type='fec_deep_enrich'`, `source_group='fec_reclaim'`,
  `prompt_data={first_name,last_name,city,state,zip,recover:[employer,occupation,amount,date,committee]}`
  → produced 80,239 tasks spanning 1,306 lumped people.

## Verification queries

```sql
-- how many true people are hiding in a lumped child table
SELECT count(*) FROM (
  SELECT lower(trim(p.first_name||' '||p.last_name)), lower(trim(a.city)), lower(trim(a.state))
  FROM people.addresses a JOIN people.people p ON p.id=a.person_id
  GROUP BY 1,2,3
) x;

-- distribution: how lumped is each person? (1 = clean, 100+ = badly merged)
SELECT CASE WHEN cnt=1 THEN '1' WHEN cnt<=5 THEN '2-5' WHEN cnt<=20 THEN '6-20'
            WHEN cnt<=50 THEN '21-50' WHEN cnt<=100 THEN '51-100' ELSE '100+' END bucket,
       count(*) AS people, sum(cnt) AS address_rows
FROM (SELECT person_id, count(*) cnt FROM people.addresses GROUP BY person_id) x
GROUP BY bucket ORDER BY min(cnt);
```

## Repair technique (working, tested 2026-09-09)

Re-link a lumped child table (addresses) back to correctly-scoped people. Tested on
the worst case: AMY ROY = 249 addresses / 40 states / 224 cities → 228 distinct
people. Live tool: `/home/successbrian/scripts/address_relink.py` (dry-run + commit
modes). All steps run in ONE atomic transaction — temp tables do NOT survive across
separate `psql -c` invocations, so use a single stdin/`-f` block.

```sql
BEGIN;
-- 1. backup current links (makes it reversible)
CREATE TABLE people.addresses_relink_backup AS
  SELECT id AS address_id, person_id AS old_person_id FROM people.addresses;

-- 2. create ONE person per (name, city, state) group; tag for idempotency + rollback
INSERT INTO people.people (first_name, last_name, city, state, source, status, created_date, extra_data)
SELECT min(p.first_name), min(p.last_name), min(a.city), min(a.state),
       'address_reclaim', 'new', NOW(),
       jsonb_build_object('addr_relink_key',
          lower(trim(min(p.first_name)))||'|'||lower(trim(min(p.last_name)))||'|'||
          lower(trim(min(a.city)))||'|'||lower(trim(min(a.state))))
FROM people.addresses a JOIN people.people p ON p.id = a.person_id
GROUP BY lower(trim(p.first_name)), lower(trim(p.last_name)), lower(trim(a.city)), lower(trim(a.state));

-- 3. key -> new-person map
CREATE TEMP TABLE _relink_map AS
  SELECT id AS new_person_id, extra_data->>'addr_relink_key' AS key
  FROM people.people WHERE source='address_reclaim';
CREATE INDEX ON _relink_map(key);

-- 4. reassign addresses
UPDATE people.addresses a SET person_id = m.new_person_id
FROM people.people p, _relink_map m
WHERE a.person_id = p.id
  AND m.key = lower(trim(p.first_name))||'|'||lower(trim(p.last_name))||'|'||
               lower(trim(a.city))||'|'||lower(trim(a.state));
COMMIT;
```

Rollback:
```sql
UPDATE people.addresses a SET person_id = b.old_person_id
FROM people.addresses_relink_backup b WHERE a.id = b.address_id;
DELETE FROM people.people WHERE source='address_reclaim';
```

### Verify BEFORE committing — rolled-back sample test
Run the create+reassign logic against a small sample inside `BEGIN...ROLLBACK` and
assert the counts match: `created == distinct_groups` AND `reassigned ==
sample_addresses`. Nothing commits, so it's safe to iterate on the SQL before the
real 785K-person write.

### Zip-level disambiguation (the residual)
name+city+state is ~94% clean on the worst case. Within a city, break ties by zip:
same zip => same person (correct merge; includes ZIP+4 variants and moved-within-town);
different zips => possibly different people — the ~6% residual that only deep data
(employer/occupation) can split. Report the residual honestly; don't claim perfection.

### Orphan caveat
Reassigning addresses strands the old lumped person's emails/phones/relatives (they
stay on the now-address-less original id). That is a SEPARATE, harder re-link. For
property/wealth qualification the address-only split is sufficient; for contact data
you must separately re-link emails/phones to the new address-scoped people.

### DB-script pitfalls (hit while building the repair tool)
- `sudo -u postgres psql -f <tmpfile>` fails: `tempfile.mkstemp` makes 0600 files owned
  by your user; the postgres user (via sudo) can't read them (EACCES). Pipe SQL via
  stdin instead — `subprocess.run(["sudo","-u","postgres","psql","-d",DB,"-q"], input=SQL)`.
- Temp tables don't survive across separate `psql -c` calls (each `-c` is a new session).
  Run multi-step SQL in ONE session wrapped in `BEGIN; ... COMMIT;` for atomicity.

