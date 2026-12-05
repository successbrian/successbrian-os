# NPI Cron-Mode Pitfalls — Aug 21, 2026 Cycle

## Summary

Aug 21, 2026 Fresno NPI discovery cycle found **531 new leads** from 18 extended
clinical taxonomies across 25 Fresno metro cities. Three critical bugs were
discovered and fixed during this cycle.

## Three Critical Pitfalls

### 1. `curl_json` missing `text=True` silently drops ALL API results

When `subprocess.run` is called with `capture_output=True` but without `text=True`,
`r.stdout` is `bytes`. The guard `r.stdout[0] != '{'` compares an integer
(ASCII 123 = `{`) to the string `'{'`, which is **always True** in Python 3.
The function returns `None` for every API response, resulting in 0 providers
found while appearing to work normally with no errors.

**Symptom:** 468 API calls, 0 providers returned, no error messages.

**Fix:** Add `text=True` to `subprocess.run(...)`:
```python
# BROKEN — r.stdout is bytes, r.stdout[0] is int 123, always != '{'
r = subprocess.run(["curl", "-sL", "--compressed", "-A", "Mozilla/5.0", url],
                   capture_output=True, timeout=30)

# FIXED — r.stdout is str, r.stdout[0] is '{'
r = subprocess.run(["curl", "-sL", "--compressed", "-A", "Mozilla/5.0", url],
                   capture_output=True, text=True, timeout=30)
```

Alternative fix without `text=True`: change the check to
`r.stdout[:1] != b'{'`.

### 2. NPI API `city` parameter matches MAILING address, not practice LOCATION

When querying `?city=fresno`, the NPI API returns providers whose **MAILING**
address is in Fresno, not their **LOCATION** (practice) address. Providers may
have Fresno mailing addresses but practice in other cities (San Francisco,
Modesto, Bakersfield, Reedley, Oakhurst, etc.).

**Symptom:** Sample new candidates included providers in San Francisco, Sun Valley,
Roanoke, Atascadero, Portsmouth — all returned for a `city=Fresno` query.

**Verified impact:** Of 2,814 providers returned for `city=fresno` + extended
taxonomies, **309 (11%)** had LOCATION addresses outside Fresno metro and were
filtered out.

**Fix:** Always filter by `address_purpose == 'LOCATION'` and check the LOCATION
city against the extended city whitelist *before* accepting a provider:
```python
for addr in provider.get("addresses", []):
    if addr.get("address_purpose") == "LOCATION":
        loc_city = addr.get("city", "").lower().strip()
        if loc_city not in FRESNO_EXTENDED_CITIES:
            continue  # skip — practice location outside target metro
        break
```

### 3. Pipeline linking `NOT IN` subquery times out on large pipeline tables

Using `p.id NOT IN (SELECT person_id FROM people.pipelines WHERE pipeline='<pipeline>')`
on tables with 700K+ pipeline rows exceeds the 300s psql timeout. The subquery
scans the entire pipelines table for each candidate.

**Symptom:** Pipeline linking query times out after 300 seconds with 0 rows linked.

**Fix:** Set `created_date` explicitly in the INSERT (the column has no DEFAULT),
then filter pipeline linking by `created_date` + batched `NOT EXISTS` + `LIMIT`:
```sql
-- Set created_date explicitly in INSERT
INSERT INTO people.people (..., created_date, ...)
VALUES (..., NOW(), ...);  -- or '{timestamp}'::timestamp

-- Then link in batches using created_date filter
INSERT INTO people.pipelines (person_id, pipeline, status, lead_score, city, state, country)
SELECT p.id, 'oliabo_nashville', 'suspect', p.lead_score, p.city, p.state, p.country
FROM people.people p
WHERE p.source = 'nashville_search'
  AND p.created_date >= '{cutoff}'::timestamp
  AND LOWER(p.city) IN ('fresno','clovis','madera','visalia','tulare','hanford')
  AND NOT EXISTS (
      SELECT 1 FROM people.pipelines pl
      WHERE pl.person_id = p.id AND pl.pipeline = 'oliabo_nashville'
  )
LIMIT 5000;
```

The `created_date` filter + `source` index narrows the scan to recently-inserted
records only, making the `NOT EXISTS` subquery fast.

## Additional Notes

- **NPI dedup pre-load:** Querying `extra_data->>'npi'` across the entire 200M+
  `people.people` table times out. Query only NPI-tagged sources (e.g.,
  `source IN ('npi_fresno_metro', 'nashville_search_npi', ...)`) which uses the
  indexed `source` column for fast pre-filtering.

- **Name+city dedup:** Full-table scan for name+city fingerprints works for
  Fresno metro (112K records) but may time out on larger regions. The
  `source`-filtered approach is preferred.

- **Extended taxonomy productivity:** Core 16 taxonomies (chiropractor,
  nutritionist, physician, etc.) yield 0 net-new across all 25 Fresno metro
  cities. Extended clinical/behavioral health taxonomies (family medicine,
  internal medicine, pediatrics, emergency medicine, preventive medicine,
  addiction medicine, clinical social worker, etc.) still produce net-new
  providers. 18 taxonomies × 25 cities = 468 API calls yielded 2,814 providers,
  531 net-new after dedup + location filtering.