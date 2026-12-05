# people_unified address re-link — session detail (2026-09-09)

## Scale of the lumping
- `people.addresses`: 1,119,595 rows collapsed onto only 38,827 person_ids (~29 addrs/person).
- Target = 824,310 distinct (name+city+state) people → net ~785K new people.
- 35,604 people to SPLIT (addresses span >1 city/state); 5,801 groups to MERGE (same
  name+city+state scattered across >1 person_id); 3,222 already single-location (clean).

## Root cause chain
Old scraper stored name-keyed `msv_addresses` JSON; `/home/agents/workspace/migrate_all.py`
matched people by NAME ONLY (`normalize_name` → `matched_person_id`) and exploded the arrays
into `people.addresses` (`INSERT ... source='msv'`). The current MSV scraper writes NO addresses
(confirmed: no `INSERT INTO people.addresses` anywhere in /home/people_enricher, incl. .bak/.v2).

## Worst case: AMY ROY (person 2376236)
249 addresses, 40 states, 224 cities → re-link splits into 228 people (one per city+state).
Residual ambiguity audit: 17 cities had 2+ addresses. 11 were same-zip (same person, correct
merge); 6 were genuinely multi-zip — Portland OR (97211/97214/97219), Fresno, Los Angeles,
New York, Providence, Sarasota — i.e. same-name-same-city DIFFERENT people, which only
employer/occupation (FEC deep data) can break apart.

## Unique index that broke the first commit
`idx_addresses_unique` = UNIQUE (person_id, street, city, state)
  WHERE street IS NOT NULL AND city IS NOT NULL.
8,520 duplicate (name+city+state+street) rows collided on reassignment → txn aborted & rolled
back cleanly (verified: 0 reclaim people, 1,119,595 addrs, 38,827 people unchanged).

## Dedup (Step 3.5, added BEFORE reassignment)
```sql
DELETE FROM people.addresses a
USING (
  SELECT id FROM (
    SELECT a.id, ROW_NUMBER() OVER (
      PARTITION BY lower(trim(p.first_name)), lower(trim(p.last_name)),
                   a.city, a.state, a.street
      ORDER BY a.id) rn
    FROM people.addresses a JOIN people.people p ON p.id=a.person_id
    WHERE a.street IS NOT NULL AND a.city IS NOT NULL
  ) t WHERE t.rn > 1
) d WHERE a.id = d.id;  -- deletes 8,520
```

## Reassign (Step 4)
```sql
UPDATE people.addresses a SET person_id = m.new_person_id
FROM people.people p, _relink_map m
WHERE a.person_id = p.id
  AND m.key = lower(trim(p.first_name))||'|'||lower(trim(p.last_name))||'|'||
              lower(trim(a.city))||'|'||lower(trim(a.state));
```

## Rollback (keep the backup table around)
```sql
UPDATE people.addresses a SET person_id = b.old_person_id
FROM people.addresses_relink_backup b WHERE a.id = b.address_id;
DELETE FROM people.people WHERE source='address_reclaim';
```

## Tool
`/home/successbrian/scripts/address_relink.py` (`--dry-run` read-only | `--commit`).
New people tagged `source='address_reclaim'` with `extra_data.addr_relink_key` for idempotency.

## Downstream (in-progress / planned)
- FEC donor deep re-scrape: 80,239 tasks created in `people.tasks`,
  `task_type='fec_deep_enrich'`, `source_group='fec_reclaim'`, `prompt_data` holds
  first_name/last_name/city/state/zip + `recover=[employer,occupation,amount,date,committee]`.
  No worker built yet — tasks sit unclaimed until one exists.
- Property/wealth qualification (owner, beds/baths, owner-occupied via assessor mailing
  address) is the next layer for life-insurance/annuity lead scoring. See
  `references/property-wealth-enrichment.md`.
