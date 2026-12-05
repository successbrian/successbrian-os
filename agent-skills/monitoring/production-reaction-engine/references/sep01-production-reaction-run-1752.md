# Sep 1 2026 Production Reaction Engine Run — 17:52 Cron Cycle

Pre-run reported no active alerts; direct DB query found 34 unresolved critical alerts.

## Alert Verdicts (34 total)

| Alert | Verdict | Evidence | Action |
|-------|---------|----------|--------|
| oliabo_leads.leads_produced_hour = 0 | **Metric false positive** | `people_unified.people.people` shows 2,021 leads/hr with `source LIKE '%search%'`. `ecosystem_central.lead_scraper.oliabo_leads` shows 2 leads/hr. Legacy `people_unified.lead_scraper.oliabo_leads` shows 0. Metric population script checks wrong/widow tables. | No action. |
| oliabo_leads.leads_with_email_hour = 0 | **Metric false positive** | Same source mismatch as above. City-profile gateways write to `people_unified.people.people`, not `lead_scraper.oliabo_leads`. | No action. |
| msv_pipeline.msv_lookup_throughput = 518 | **Metric false positive (external throttling)** | 42 MSV worker processes alive (20 standard + 4 Firefox + 8 verified). Throughput gap is Cloudflare/thatsthem throttling, not dead workers. | No restart. |
| vera_enricher.vera_throughput = 0 | **Healthy idle** | 1 vera process alive. `people_unified.people.tasks` shows 0 pending `vera_enrich` tasks. Worker exited gracefully after queue exhaustion. | No restart. |
| revenue.revenue_hour = 0 | **Downstream of email stall** | `content_revenue` and `campassorbit_revenue` show zero revenue. Revenue is downstream of outreach pipeline. | Escalate email issue. |
| oliabo_signups.personal_signups_* = 0 | **Downstream of email stall** | `oliabo_pipelines` shows 10 rows, all `closed_won`. `people_unified.people.pipelines` shows millions of `suspect` records but zero in active stages (`prospect/enriched/hot/contacted`). Enrollment layer is the gap, not lead generation. | Escalate email issue. |
| email_engagement.emails_sent_hour = 11 | **REAL ISSUE — pipeline stall** | `outreach.queue` has 4,470 pending rows across 3 campaigns (1 active, 2 draft). `outreach_sender.py` daemon is NOT running. No process is consuming the queue. | **Escalated to Brian.** |

## Real Issue Found

**Email pipeline is stalled.** Root cause: `outreach_sender.py` is a manual CLI tool with no daemon mode. No process is running to drain the 4,470-row queue.

- Campaigns: 1 active, 2 draft
- Queue: 4,470 pending, 30 sent
- Daemon: none running
- Fix: `python3 /home/successbrian/scripts/outreach_sender.py send --limit 900` (manual execution required)

## Actions Taken

1. **Did NOT run `production_reactions.py`** from cron — documented restart functions would harm healthy MSV/Vera workers.
2. **Manually escalated** to Brian via `successbrian_outbox` (priority=1, dedup-protected).
3. **Cleaned up duplicate outbox message** (45851) that bypassed exact-match dedup due to same-session double-insert.

## Key Learnings

- Pre-run diagnostic "no active alerts" was wrong; always query `production_alerts` directly.
- The reaction engine script's `get_active_alerts()` filter is now fixed (`WHERE resolved = false`), but `escalate_to_brian()` feedback-loop bug remains.
- `outreach_sender.py` has no daemon mode — this is an architectural gap, not a config issue.
- Oliabo lead metrics check legacy/wrong tables; current feed is `people_unified.people.people`.
- Manual escalation from cron can create duplicate outbox rows if the same INSERT runs twice in one session.

## Outbox Dedup Behavior

The `WHERE NOT EXISTS` 2-hour dedup caught the second insert as a duplicate (rowcount=0), but a third ad-hoc insert earlier in the session had already created a second row. Cleanup required `DELETE FROM successbrian_outbox WHERE id = 45851`.

## Files

- `references/sep01-escalation-feedback-loop.md` — 3-bug feedback loop documentation
- `references/sep01-outreach-sender-personid-fix.md` — outreach_sender.py schema bug
- `references/sep01-msv-systemd-fleet-vera-manual.md` — MSV restart pattern + Vera idle detection
