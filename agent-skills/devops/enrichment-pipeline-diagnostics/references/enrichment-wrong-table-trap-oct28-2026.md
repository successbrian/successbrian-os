# Enrichment Wrong-Table Trap — Persistent Cron Bug (Oct 9-28 CDT)

## The Bug (Confirmed Oct 28 07:30)
The enrichment heartbeat cron job connects to `ecosystem_central` database and queries `people_unified.people` — **this table does NOT exist in ecosystem_central**. Every heartbeat run since creation has failed silently with "relation does not exist."

## Correct Target
`ecosystem_central.public.people_people` — 36 rows, UUID PK, direct email/phone/occupation columns.
- 24/36 missing email, 28/36 missing phone, 0 missing occupation
- Quality pass rate (email+phone+occupation all present): 0%

## Why It Keeps Happening
Each session rediscovering the wrong table because the cron job spec was never corrected. The skill now has 40+ notes about this same trap. The root cause is simple: the heartbeat script connects to the wrong database.

## Fix Required
Update the heartbeat cron spec to query `public.people_people` against `ecosystem_central` database, not `people_unified.people`.

## Alternative Targets
- `people_unified.public.people_people` (47 rows, integer PK, enrichment in separate lookup tables: people_emails, people_occupations) — requires `psql -h localhost -U successbrian -d people_unified`
- `ecosystem_central.public.people` (211M rows, FDW foreign table) — requires different connection, COUNT(*) works but WHERE queries timeout at 300s
- `people_organizations` (509,485 rows, primary_email/primary_phone columns) — 1% have email, 49% have phone, 0% have both

## Session Log
- Oct 9: First discovery of wrong-table bug
- Oct 13-27: Multiple sessions re-discovering the same issue
- Oct 28 07:30: Latest re-discovery — same bug, same symptom (0 records enriched)

## Sources
Cron enrichment heartbeat runs, Oct 9-28 2026. Live psql queries on ecosystem_central and people_unified databases.
