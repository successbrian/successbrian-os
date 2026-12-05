# MSV Metric Ground Truth — Sep 9, 2026 Session Evidence

Question asked (Brian): "How is MSV scraping going? Goal 30K/day. Are Lyra, SBOS, and Enrichment Specialist working together appropriately?"

Answer required reconciling FOUR contradicting counters. This file is the evidence + inventory so future sessions skip the 30-minute reconciliation.

## The four counters (all checked 2026-09-09 ~09:05-09:15 CDT)

| # | Counter | Where | What it counts | Sep 8 value | Trust? |
|---|---------|-------|----------------|-------------|--------|
| 1 | REAL scrapes | people_unified.people.people.msv_date | actual profile writes (upsert-by-name stamps msv_date=NOW()) | **12,945** | ✅ GOVERN HERE |
| 2 | Tasks done/completed | people_unified.people.tasks task_type IN (msv_enrich, msv_lookup, verified_msv_enrich), status done/completed | status flips incl. mass markings w/o person write | ~89K (my query) / 144,133 (production_daily msv_enrich_completed_today) | ❌ inflated |
| 3 | Daily goal tracker | successbrian_os.daily_msv_metrics (postgres DB), written by /home/agents/workspace/scripts/msv_metrics_tracker.sh (5-min cron) | people.tasks status flips since midnight CDT (05:00 UTC); goal=30000 | — (Sep 9 09:10: 7,558 = 25.2%) | ⚠️ task-based, but goal 30000 is the registered number |
| 4 | Legacy queue | people_unified.public.msv_queue | frozen: 41,720 pending / 8,280 completed, MAX(created_at)=2026-06-22 | — | ❌ dead path |

Also: ecosystem_central.production_daily (pipeline_name='msv_pipeline') metrics:
- msv_enrich_completed_today: Sep 7 = 17,132 → Sep 8 = 144,133 (8x jump in one day — metric instability itself is the tell)
- msv_enrich_24h: bounced 31,971 (Sep 7) ↔ 202,157 (Sep 8) ↔ 280,111 (Sep 4)
- target_value on these rows = 10,000 (stale; goal is 30K)
- on_track = t even at 2,000% "attainment" → auto-reactions never fire

## Real daily scrapes (people.people.msv_date), 10 days to Sep 9 09:15

Aug 30: 4,202 | Aug 31: 9,493 | Sep 1: 10,607 | Sep 2: 9,519 | Sep 3: 12,087 | Sep 4: 9,042 | Sep 5: 5,505 | Sep 6: 766 | Sep 7: 3,475 | Sep 8: 12,945 | Sep 9 (by 09:15): 10,636

Pace check: Sep 9 last-hour = 1,267 → ~30.4K/day equivalent. First hour+ morning pace at goal level ever seen; previous mornings were ~1/3 of it. As of Sep 9, **30K had never been hit on a full day**.

## Queue / feeder reality (Sep 9)

- Feeder = /home/people_enricher/msv_task_queue.py feeder (systemd msv-task-queue-feeder.service). Logs: "Queue already has N pending tasks; feed skipped" — N grew 765,699 (Sep 8 21:38) → 792,228 (Sep 9 07:38) = +26.5K/10h ≈ +2.6K/hr net. It feeds people.tasks, NOT public.msv_queue.
- people.tasks pending (created in last 2 days alone): msv_enrich 146,389 + msv_lookup 126,742. Total msv pending across types ≈ 1.42M (matches Lyra's recurring "MSV Lookup backlog" warning).
- msv-task-queue-feeder.timer + msv-task-queue-collector.timer last fired Sep 7 ~15:38/15:45 (systemd list-timers) while the feeder python process self-looped and kept logging — timer vs process disconnect (two-layer pattern again).
- Spotcheck /home/successbrian/msv_spotcheck.sh (15-min cron): "scrapers: 8/8 active" but new_people 0/hr, relatives 0/hr, emails 171/hr (756/day) → liveness ≠ output.

## Fleet inventory (Sep 9)

35 active msv services: msv-scraper@1-20 (v3 scraper), msv-firefox@1-8, verified-msv-scraper@1-8 (4 shown), msv-worker@1-3; 108 chromium/firefox playwright procs. Mixed generations running simultaneously. journalctl msv-scraper@1 at 09:10-09:11: repeated "Browser.new_context: Connection closed while reading from the driver" + "Cycle complete: processed=0, blocks=0" — 15 min after the 08:55 hourly restart, i.e. slow/stuck recovery, not the normal 2-5 min reconnect window.
Python parent procs all read 0.0% CPU — normal for Playwright workloads (work is in chromium children); do not read as idle.

## Open action (offered to Brian, NOT yet applied)

Proposed: redefine the 30K daily metric + alert path to count people.people WHERE msv_date >= midnight CDT (target 30000) so Lyra/SBOS auto-reactions fire honestly when pace < ~1,250/hr. Also fix production_daily target_value 10,000 → 30,000 and its source query. Awaiting Brian's go-ahead as of session end.

## Relevant scripts (paths)

- /home/agents/workspace/scripts/msv_metrics_tracker.sh — 5-min cron, writes successbrian_os.daily_msv_metrics (goal hardcoded 30000)
- /home/successbrian/msv_spotcheck.sh — 15-min cron → /home/successbrian/logs/msv_spotcheck_cron.log
- /home/people_enricher/msv_task_queue.py — feeder/collector logic (feeds people.tasks)
- /home/successbrian/scripts/hourly_browser_restart.sh — :55 hourly playwright driver restart
- msv-throughput-check.timer (hourly) + msv-enrich-tracker.timer (30-min) — one-shot service timers
