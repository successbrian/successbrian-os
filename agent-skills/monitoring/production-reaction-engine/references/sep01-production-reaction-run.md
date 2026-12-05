# Sep 1 2026 Production Reaction Engine Run

Pre-run reported no alerts; direct DB query found 6 unresolved alerts.

| Alert | Verdict | Action | Outcome |
|-------|---------|--------|---------|
| vera_throughput=0 | False positive — queue exhausted | No action. Process exited gracefully after 5 empty cycles. `people.tasks` shows 0 pending vera_enrich. | Worker correctly idle. |
| revenue_hour=0 | Accurate zero | Already escalated at 12:34/12:37. Dedup active. | Escalated to Brian. |
| msv_lookup_throughput=333 | Genuinely degraded (~12%) | Fleet restarted. 33 workers active (1 Firefox degraded). | Throughput recovering; metric lags 1-2h after restart. |
| personal_signups_hourly=0 | Accurate zero | Already escalated. Dedup active. | Escalated to Brian. |
| leads_with_email_hour=0 | Metric false positive | Email pipeline is processing (287 enrichments last hour). Metric population script stale. | No action needed. |
| leads_produced_hour=0 | Metric false positive | `lead_scraper.oliabo_leads` shows 99 leads in last hour (352 in last 3h). Metric script checking wrong source. | No action needed. |

## Oliabo-lead gateway crash loop — RESOLVED

- Restart counter at 4,307+. Two stale `gateway run --replace` processes (PIDs 55109, 61571) holding `state.db`.
- Killed stale PIDs. Systemd auto-recovered: gateway `active (running)` since 13:52:06, Main PID 50580.
- Cron jobs healthy; next lead-ingestion run at 14:00.

## Duplicate outbox cleanup

Production reaction script created duplicate Brian notifications due to exact-match dedup bypass (slight wording differences). Cleaned up to 1 message per issue.

## Alert count increase after reaction run

Running `production_reactions.py` from this cron context increased active alerts from 6 to 15. This is expected due to the unfixed `escalate_to_brian()` feedback-loop bug. Do not run the reaction script from cron.

## Files

- `references/sep01-msv-systemd-fleet-vera-manual.md` — MSV restart pattern + Vera manual worker
- `references/sep01-oliabo-lead-crash-loop.md` — Gateway crash loop recovery
- `references/sep01-escalation-feedback-loop.md` — 3-bug feedback loop documentation
- `references/sep01-deferred-escalation-dedup-fix.md` — Deferred escalation timing + dedup fix
