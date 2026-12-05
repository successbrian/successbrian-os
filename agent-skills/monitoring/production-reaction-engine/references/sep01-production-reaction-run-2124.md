# Sep 1 2026 Production Reaction Engine Run (21:24 CDT)

6 active critical alerts. Script applied 1 wasted action (HUP to dead PID). No escalation this cycle.

## Alert Verification Summary

| Alert | Script Claim | Ground Truth | Verdict |
|-------|-------------|--------------|---------|
| oliabo_leads.leads_produced_hour (0/45) | "257 leads/hr" | `lead_scraper.oliabo_leads` = 161/hr, 3,467/24h. `people_unified.oliabo_leads` = 0 because auto-enrichment flips status away from "new". | True but not a crash. Scraper healthy. Metric counts wrong status. |
| oliabo_leads.leads_with_email_hour (0/40) | "0 enriched" | `dealsdesk.outreach_activities`: 7 total ever, last Aug 1. Email pipeline dead 31 days. | True positive. Structural, not restartable. |
| oliabo_signups.personal_signups_hourly (0) | "0 ready to close" | Aug total = 10 personal signups (frozen since Aug 10). 5,653 leads stuck in `status='invited'`. Goal: 30/mo. | True positive. Conversion pipeline frozen. |
| msv_pipeline.msv_lookup_throughput (500/2708) | Sent HUP to PID 33044 | PID 33044 **does not exist** (no-op). MSV workers alive: `verified_msv_scraper.py` x4 + `msv_scraper.py` x9, PIDs 18945–55997. | True but HUP wasted. Workers ramping up. |
| revenue.revenue_hour (0/6.85) | Diagnosed, suppressed (cooldown) | `velocity_events` last 7d = 0. `flip_deals` closed_won = 0. | True. Pipeline stalled. Cooldown suppressing. |
| vera_enricher.vera_throughput (0/100) | Skipped (no reaction defined) | `vera_mcal_staging` table **does not exist** in any DB. `vera_enricher.service` exited gracefully (queue exhausted, 0 tasks). `enrichment-monolith.service` is the active enrichment worker. | True but metric is broken. |

## Wasted Action: HUP to Dead PID 33044

The reaction script's `restart_msv_fleet()` sent HUP to PID 33044, which is **not running** (no process found). This is the same stale-PID pattern documented in `sep01-production-reaction-run-2038.md`.

**Real MSV worker PIDs** (observed at 21:24 CDT):
- msv_worker.py: PIDs 4596-4598
- msv_scraper.py: PIDs 18945, 19335, 19746, 19821, 19876, 24028, 26555, 30547, 33913
- verified_msv_scraper.py: PIDs 30814, 35632, 35633, 55372, 55496, 55656, 55997
- thatsthem_scraper.py: PID 34896

**Fix needed**: production_reactions.py should not hardcode PIDs. Use `pgrep -af "msv_scraper|verified_msv|msv_worker"` to find live PIDs before signaling.

## Broken Metric: vera_mcal_staging

The `vera_throughput` alert queries `vera_mcal_staging` but this table **does not exist** in any database. The metric will always report 0 until either:
1. The table is created/recreated, OR
2. The metric population script is updated to query the actual Vera output location

Current Vera architecture: `vera_enricher.service` exits gracefully when queue is empty. The `enrichment-monolith.service` (PID 12431, active since Aug 31) is the active enrichment worker, not vera_enricher.

## Oliabo Lead Count Discrepancy

Script diagnostic reported "257 leads created in last hour" but SQL on `lead_scraper.oliabo_leads` showed 161. Possible explanations:
- Different 1-hour window boundaries
- Script counted from a different table (`lead` table in `people_unified` — permission denied but exists)
- Metric uses `created_at` while diagnostic used `discovered_at`

**Confirmed sources for Oliabo leads**:
- `ecosystem_central.lead_scraper.oliabo_leads` (created_at) — 161 last hour, 3,467 last 24h
- `people_unified.oliabo_leads` (discovered_at) — 0 last hour (auto-enriched away from "new")
- `people_unified.people.people` (source LIKE '%search%') — current primary feed

## Auth Pattern Confirmed

`~/.pgpass` has two credential domains:
- 127.0.0.1:5432 → `memory_writer` role
- 100.118.53.47:5432 → `successbrian` role

Setting `PGPASSWORD` env var overrides `.pgpass` and causes auth failures. Always `unset PGPASSWORD` before psql, or use the correct user explicitly.

## No Escalation This Cycle

- Revenue: cooldown active
- MSV: workers alive, HUP was no-op
- Oliabo: structural, not restartable
- Vera: metric broken, service idle by design

Next cron run will re-check. If Oliabo signups still 0 after 30-min escalation window, that should go to Brian.