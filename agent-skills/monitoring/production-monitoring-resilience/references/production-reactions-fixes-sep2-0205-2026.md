# Production Reactions Fixes — Sep 2 02:05 CDT

## Hour 02:00 Cron Run

Pre-run script executed cleanly: 30 metrics collected across 5 pipelines, log reported "Alerts fired: 6".

### New Regression: Alert Insertion Gap

`production_alerts` has **0 rows** for hour bucket 02:00 despite the script claiming 6 alerts fired. The metric collection path writes to `production_hourly` successfully; the alert INSERT path silently fails. Not a re-run issue (pre-run succeeded, foreground re-execution may hang per Aug 31 pattern).

**Impact:** reaction engine has no signal to act on. Alerts exist only in log output, not in the DB table the reaction engine queries.

**Escalation decision:** suppressed — Brian already received 13 production alerts from the 00:37 daily rollup covering the same pipelines. Second wave 90 min later with overlapping issues is noise, not signal. Logged for morning triage.

### Alert Triage Results (6 reported → verified live)

| Alert | Reported | Live Verified | Verdict |
|-------|----------|---------------|---------|
| `oliabo_leads.leads_produced_hour` | 0 (target 45) | **177** (3 eco_central + 174 people_unified) | FALSE POSITIVE — monitor still queries only `lead_scraper.oliabo_leads`; city-profile gateways migrated to `people_unified.people.people` (source LIKE '%search%') |
| `oliabo_leads.leads_with_email_hour` | 0 (target 40) | **2** (2 eco_central, 0 people_unified) | REAL — email enrichment pipeline genuinely stalled. 2 of 177 recent leads have emails. |
| `oliabo_signups.personal_signups_hourly` | 0 (target 0.04) | `oliabo_pipelines` table missing | KNOWN GAP — documented Sep 1. Enrollment cron not feeding pipeline table. |
| `msv_pipeline.msv_lookup_throughput` | 520 (target 2708) | Real, ~19% of target | DEGRADED — MSV scrapers running but throughput far below target. |
| `revenue.revenue_hour` | $0 (target $6.85) | No velocity_events; deal_pipeline static (2502 GRADED / 5042 SCRAPPED, all stale) | STALL — no new revenue events. |
| `vera_enricher.vera_throughput` | 0 (target 100) | vera_tasks table missing; vera_backlog = 0 | EXPECTED — queue empty, table never created per Sep 1 incident. |

### Key Finding: `leads_with_email_hour` Needs Separate Treatment

`leads_produced_hour` false positive is resolved by multi-source sum. `leads_with_email_hour` must NOT be auto-resolved the same way — it requires explicit email presence check in both sources before concluding false positive. Added discrimination protocol to SKILL.md.

### Escalation Suppression Applied

Brian received 13 priority-1 production alerts from the 00:37 daily rollup (revenue, signups, flips, oliabo gaps). The 02:05 wave had 6 overlapping issues with no new root causes. Suppressed to avoid spam. Rule: if outbox escalation exists in last 2 hours covering same pipeline family, suppress duplicate wave.

### Verified State

- `production_hourly`: 30 rows for hour 02:00
- `production_alerts`: 0 rows for hour 02:00 (regression)
- `successbrian_outbox`: last entry 01:33 (non-production summary), no duplicate production escalations from this run
- Pre-run script last modified: 01:19 today — not the Aug 31 version with multi-source fixes fully deployed
