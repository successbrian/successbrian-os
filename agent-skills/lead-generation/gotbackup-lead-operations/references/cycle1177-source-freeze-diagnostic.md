# Source Data Freeze/Overwrite Diagnostic — Cycle #1177 (Sep 18, 2026)

**Trigger**: 0/0 verified prospects across ALL sources after SQL filter verified correct AND infrastructure healthy AND gates aligned.

**Distinction from Cause 3 (ORDER BY quality collapse)**: Cause 3 has contaminated data in the ID range — valid records exist deeper in the DB but the query grabs the worst batch first. Source freeze means NO valid records exist in the cycle window because the entire recent dataset is stale junk.

## Freeze Detection SQL

```sql
-- Step 1: Check if ANY records were created in the cycle window
SELECT source,
       COUNT(*) AS total,
       COUNT(*) FILTER (WHERE created_date >= '2026-09-16' AND created_date < '2026-09-19') AS in_cycle_window,
       MIN(created_date) AS oldest,
       MAX(created_date) AS newest
FROM people.people
WHERE source IN ('cslb_contractors','lslbc_la_contractors','health-scout','npi_atlanta','six_state_scraper','npi_clovis','npi_visalia','npi_fresno_metro','fresno_search','atlanta_church_staff','fastexpert_realtor')
GROUP BY source ORDER BY source;
-- If in_cycle_window = 0 for ALL sources → SOURCE FREEZE
```

```sql
-- Step 2: How many records survive SQL free-email filter in ID range?
SELECT source, COUNT(*) FROM people.people
WHERE source IN ('cslb_contractors','lslbc_la_contractors','npi_atlanta','six_state_scraper','fastexpert_realtor','health-scout','npi_clovis','npi_visalia','npi_fresno_metro','fresno_search','atlanta_church_staff')
AND id >= 240494000
AND primary_email ~ '@' AND primary_email != ''
AND primary_email !~* '(gmail|yahoo|hotmail|aol|outlook|live|msn|icloud|me|mac|protonmail|inbox|gmx|comcast|verizon|earthlink|juno|bellsouth|sbcglobal|att)\.com$'
GROUP BY source ORDER BY source;
-- Cycle #1177 result: cslb=435, lslbc=1610, health-scout=618, six_state=246 (others=0)
```

```sql
-- Step 3: After ALL Python validation gates, how many survive?
-- If 0 pass all gates but Step 2 shows thousands → gates are working but data is uniformly junk
SELECT source, COUNT(*) FROM people.people
WHERE source IN ('cslb_contractors','lslbc_la_contractors','npi_atlanta','six_state_scraper','fastexpert_realtor','health-scout','npi_clovis','npi_visalia','npi_fresno_metro','fresno_search','atlanta_church_staff')
AND id >= 240494000
AND primary_email ~ '@' AND primary_email != ''
AND primary_email !~* '(gmail|yahoo|hotmail|aol|outlook|live|msn|icloud|me|mac|protonmail|inbox|gmx|comcast|verizon|earthlink|juno|bellsouth|sbcglobal|att)\.com$'
AND occupation IS NOT NULL AND occupation != ''
AND first_name !~ 'Dr|Council|Main|Street|Book|Contact|Directory'
AND last_name !~ 'Nurse|Patient|Staff|Council'
GROUP BY source ORDER BY source;
-- Cycle #1177 result: 0 across ALL sources
```

## Cycle #1177 Sep 18 Evidence

| Source | Records in ID range | created_date | In cycle window (Sep 16-18) | Occupation non-empty |
|--------|-------------------|--------------|----------------------------|---------------------|
| cslb_contractors | 970 | 2026-08-19 | **0** | 0/970 (all empty) |
| lslbc_la_contractors | 3,786 | 2026-08-19 | **0** | — |
| health-scout | 2,010 | 2026-08-28 | **0** | — |
| six_state_scraper | 273 | 2026-09-08 | — | — |
| npi_atlanta | 0 (in range) | 2026-08-19 | **0** | — |
| (6 others) | 0 (in range) | — | **0** | — |

**Total records surviving SQL filter: 2,909 → All 2,909 failed Python validation (100% rejection)**

## Fix

Source freeze requires **re-importing source data**, not adjusting filters or queries:
1. Identify what refreshed the source (CSLB scraper, NPI API, Health-Scout endpoint, etc.)
2. Trigger a re-scrape of all frozen sources
3. Verify data quality (created_date should show Sep 16-18 timestamps, not August)
4. Re-enable sources in cycle scripts after verification
