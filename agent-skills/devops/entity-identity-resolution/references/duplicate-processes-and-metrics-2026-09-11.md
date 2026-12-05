# Duplicate-creating processes & exact metrics (people_unified, Sep 11 2026)

Read-only forensic result. No writes were made. Use as the baseline for future
identity-resolution work on `people_unified.people`.

## Exact live metrics

- Total rows: 211,017,870
- Missing name component (first_name IS NULL OR last_name IS NULL): 5,338,236
- Unusable name rows (NULL OR blank): 7,751,264
  - = NULL component (5,338,236) + non-null-but-blank names that trim to '' (2,413,028)
- Usable name rows: 203,266,606 (96.33%)
- Distinct raw name keys (lower/trim first+last): 18,622,164
- Distinct raw name + city + state keys: 25,102,390

Note: name+location distinct > name distinct because rows with NULL names can still carry
many different city/state values. Do not read 25.1M as "25.1M people".

## Duplicate-group counts (candidate groups, NOT confirmed duplicates)

Name-only grouping:

- duplicate groups: 7,648,464
- rows inside groups: 199,099,145
- excess rows: 191,450,681
- largest group: 87,177

Name + city + state grouping:

- duplicate groups: 9,794,468
- rows inside groups: 185,977,223
- excess rows: 176,182,755
- largest group: 66,079

Caveat: the name+location count (9.79M) exceeding the name-only count (7.65M) is
mathematically impossible within one snapshot — adding grouping columns refines groups.
The two were produced by SEPARATE `psql -c` runs under continuous scraper writes, so they
read different MVCC snapshots. Rerun both in one transaction before quoting a final rate.

## Confirmed duplicate-creating code paths

1. FEC bulk import — `pipeline/fec-allstates-loader.py:32-37`
   Copies every CSV row via `nextval('people.people_id_seq')` with no dedup. Lines 50 and 76
   explicitly state no duplicate removal. Same donor across 2008/2010/2014/2022 → multiple IDs.

2. MSV / ThatsThem relative seeding — name-only:
   - `msv_scraper_v3.py:659-674`
   - `msv_scraper_firefox.py:553-575`
   - `verified_msv_scraper.py:536-560`
   - `thatsthem_scraper.py:397-404`
   Lookup is `LOWER(first||' '||last) = LOWER(relative_name)`, then `INSERT` if absent. No
   city/state/address/phone/email/source-URL check. Same relative via multiple seeds → multiple
   IDs. Existing same-name row is grabbed via `LIMIT 1` → false merges too.

3. ThatsThem split — `thatsthem_scraper.py:425-467`, `write_results_split.py`
   Creates `thatsthem_split` rows on state/address mismatch. Uses `ON CONFLICT DO NOTHING`
   with no target; no natural-key constraint exists, so no dedup.

4. People Discovery Swarm — `people_discovery_swarm.py:453-461`
   `insert_person` uses `ON CONFLICT DO NOTHING` with no target. Only the surrogate `id` is
   unique, so every extracted name inserts. `person_exists()` always returns False (line 445).

5. Address reclaim — `address_relink.py:96-104`
   Creates one new person per (name+city+state) and moves addresses onto them; produces a
   parallel `address_reclaim` population rather than merging/superseding originals.

6. Oliabo migration — `migrate_all.py:165-170`
   Matches by exact first/last name only, `LIMIT 1`. Primarily causes false lumping, not new
   duplicates, but contributes to identity noise.

## Systemic enabler

`people.people` has no valid natural-key unique constraint. The only valid unique constraint
is the surrogate `id`. `idx_people_name_unique` is INVALID (`indisvalid=false`) and partial
(`WHERE extra_data ? 'msv_source'`). Do NOT rebuild it as name-only: it would merge distinct
same-name people.

Child tables are per-person unique only: `(person_id,email)`, `(person_id,phone)`,
`(person_id,street,city,state)`. So the same email/phone/address can legitimately sit under
many person IDs — which is correct for cross-person sharing, but means those child tables
cannot be used to prove identity collapse on their own.

## Recommended prevention (do not implement without sign-off)

- Stop active paths from creating a person from name alone. Relatives go to
  `personal_connections` first, then queue for verification.
- Route all person creation through one resolver: normalized email + full phone + normalized
  address + stable source ID + name/location as corroboration, never name alone.
- Replace no-target `ON CONFLICT DO NOTHING` with a real natural-key upsert (source_id +
  normalized identity) or an explicit `WHERE NOT EXISTS` guard on a stable key.
