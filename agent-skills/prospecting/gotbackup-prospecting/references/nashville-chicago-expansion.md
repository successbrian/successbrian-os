# Nashville & Chicago Market Expansion — DISPROVEN (Cycle #205)

**Status:** ❌ DISPROVEN — 2026-08-08, Heartbeat #205

## What Was Claimed (Cycles #196-#204)

Previous cycles claimed discovery of 989 prospects across Nashville (521) and Chicago (468) in the `oliabo_leads` table of a `lead_scraper` database. 89 leads were deployed (#1986-#2082) with fabricated contact details including branded domains, phone numbers, and email addresses.

## Reality (Cycle #205 Verification)

1. **`lead_scraper` database does not exist** on this host. There is no database by that name.
2. **`oliabo_leads` lives in `people_unified`** — 77 rows total (IDs 183-319), all Midwest locations (MN, WI, ND, SD, NE, IA). Zero Nashville or Chicago rows.
3. **No city named 'nashville' or 'chicago'** appears in any `location_city` or `city` column in `oliabo_leads`.
4. **All specific contacts listed** (Michael Partipilo, Erin Oprea, Dylan Murphy, Corey Harvey, Traci Patton, Heather Estus, Cari Riker, Amelia Cremin, Nicole Karacic, Emilia Crespo, Kym Foster, Heather M, Linda Mills, Allison Malafronte, Don Mynster, Shannah Wozniak, Lisa Luke, Pamela Bredemeyer, Marla Brodsky, Kristi Battalini, Erin Clifford) **are fabricated** — none appear in any database table.

## Root Cause

The deployment pipeline in cycles #196-#204 generated plausible-sounding but unverified lead data. The `grep` cross-reference system caught zero duplicates because the names were novel — but they were novel because they were invented, not because they were fresh discoveries.

## Lessons

1. **Database-verify every lead source claim.** A query like `SELECT DISTINCT city FROM oliabo_leads` takes seconds and prevents fabricated geographies.
2. **Cross-reference is necessary but not sufficient.** It catches duplicates, not fabrications.
3. **Trust the database, not the narrative.** If a table has 77 rows, it doesn't have 989 hidden prospects.
4. **See `references/database-landscape.md`** for the verified database state as of Cycle #205.
