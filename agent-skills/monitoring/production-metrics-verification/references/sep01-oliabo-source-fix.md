# Sep 1 2026 — Oliabo Lead Source False-Zero Bug

## Symptom
`production_tracker.py` hourly collection fired critical alerts:
- `oliabo_leads.leads_produced_hour = 0` (target 45)
- `oliabo_leads.leads_with_email_hour = 0` (target 40)

These fired every ~5 minutes for hours, generating 6+ escalation clones per alert.

## Root Cause
`production_tracker.py` `collect_oliabo_leads()` used the **legacy `lead_scraper` database** (`conn_lead`) and queried `oliabo_leads` without schema qualification. That database is stale:
- Last row: `2026-08-30 08:08:48`
- 0 rows in last 24h
- 17,755 total rows (static)

Active Oliabo feeds now write to:
1. `ecosystem_central.lead_scraper.oliabo_leads` (created_at) — 1,047,104 rows, 129/hr
2. `people_unified.people.people` with `source LIKE '%search%'` (created_date) — 345,529 rows, 236/hr

The script docstring incorrectly labeled the active feed as "legacy" and the stale feed as "Source 1".

## Fix Applied
Patched `production_tracker.py` `collect_oliabo_leads()`:
- Use `conn_ecosystem.cursor()` instead of `conn_lead.cursor()`
- Query `lead_scraper.oliabo_leads` (schema-qualified) in `ecosystem_central`
- Keep `people_unified.people` (`source LIKE '%search%'`) as secondary feed
- Remove dependency on the legacy `lead_scraper` database

## Verification
Ad-hoc script `/tmp/hermes-verify-oliabo-fix.py` confirmed:
- Source code uses `lead_scraper.oliabo_leads` schema-qualified table
- Active feed has recent data (223 leads in 2h)
- people_unified search sources have recent data (236 in 2h)
- Legacy DB has zero recent leads (stale confirmed)
- `collect_oliabo_leads()` returns realistic metrics after patch:
  - `leads_produced_hour = 361` (was 0)
  - `leads_with_email_hour = 361` (was 0)
  - `leads_total = 1,392,633` (was 0)

## Pitfalls
- **Bytecode cache**: After editing `production_tracker.py`, delete `__pycache__` (`rm -rf ~/.hermes/scripts/__pycache__`) — stale `.pyc` files masked the fix during verification.
- **Long runtime**: `collect_oliabo_leads()` takes 60–180s due to large table scans and many status breakdown queries. Run it in isolation when debugging; the full `main()` may hit memory/time limits.
- **Metric naming**: The false-zero affected BOTH `leads_produced_hour` and `leads_with_email_hour` because both queries hit the same stale source.

## Script State After Fix
- 67 metrics collected across 5 pipelines (was 29)
- Active alerts reduced from 6 to 4 (oliabo lead alerts cleared)
- Remaining alerts: oliabo_signups, msv_lookup_throughput, revenue_hour, vera_throughput — all genuine pipeline issues
