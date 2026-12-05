# Aug 23 2026 — Bulk Insert Debugging Session

## Problem

Bulk insert of 874 leads (854 NPI + 20 web) into `people_unified.people` failed with
`commands ignored until end of transaction block`. Four distinct bugs identified and fixed.

## Bug 1 — Raw SQL VALUES without text quoting

**Symptom:** INSERT returns fewer rows than expected, or ROLLBACK with no error.
**Cause:** Hand-built VALUES like `(JAMES,HYNES-HARRIS,nashville_search,...)` —
unquoted text values interpreted as column references or arithmetic.
Names with spaces (`DE LA SIERRA`) break column counting; occupations with commas
(`Surgery, Surgical Critical Care`) break column separation.
**Fix:** Use CSV `\copy` — `csv.writer` handles all quoting/escaping.

## Bug 2 — Python set pollution

**Symptom:** 854 new NPI candidates found by API, but SQL INSERT returns 0 rows
(all filtered by NOT IN).
**Cause:** Python `existing_npis` set is mutated during fetch (`add(npi)`). Same
set used to populate `_existing_npis` SQL temp table → NOT IN filters ALL candidates.
**Fix:** Populate temp table via SQL `SELECT DISTINCT` from DB, not from Python set.

## Bug 3 — NOT EXISTS timeout on 200M+ row table

**Symptom:** psql times out after 300s.
**Fix:** Pre-load keys into small temp tables (~15K rows), use NOT IN — completes in
<5 seconds. NOT IN with IS NOT NULL subquery guard.

## Bug 4 — || operator returns NULL

**Symptom:** `null value in column "name_key" violates not-null constraint`.
**Cause:** `LOWER(first_name)||'|'||LOWER(last_name)` returns NULL if any operand NULL.
**Fix:** `CONCAT(LOWER(COALESCE(first_name,'')), '|', ...)` or add
`WHERE first_name IS NOT NULL AND last_name IS NOT NULL` filter.
