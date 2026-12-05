# Sep 1 2026 — 18:30 CT Production Reaction Run Findings

## Run Summary

`production_reactions.py` full run at ~18:30 CT processed **20 active alerts**. 19 were acknowledged; 1 (`email_engagement.email_engagement_hour`) has no reaction handler and remains unacknowledged.

## Automated Fixes Executed

| Alert | Fix Attempted | Result |
|-------|--------------|--------|
| `msv_pipeline.msv_lookup_throughput` (506/2708) | `sudo systemctl restart msv-scraper@*.service msv-firefox@*.service verified-msv-scraper@*.service` | **Success** — all 28 systemd units active/running |
| `vera_enricher.vera_throughput` (0/100) | `systemctl --user restart vera_enricher.service` → fallback TERM + fresh process | **Partial** — systemd restart failed (wrong unit name `vera_enricher.service` vs actual `vera_enricher.service`); fallback spawned fresh PID 6211 |
| `email_engagement.emails_sent_hour` (11/100) | `check_email_pipeline()` | **Diagnostic only** — 4,470 outreach.queue rows pending, no `outreach_sender.py` daemon running. Cannot auto-fix (manual CLI tool). |

## New Patterns Discovered

### Pattern 23: Missing Reaction for `email_engagement.email_engagement_hour`
The `reactions` dict lacks an entry for this metric. Engine prints "No reaction defined" and skips it. Alert sits unacknowledged forever. **Fix**: add entry mapping to `check_email_pipeline`.

### Pattern 24: Vera Restart Service Name Mismatch
`restart_vera_worker()` uses `vera_enricher.service` (hyphen). Actual unit is `vera_enricher.service` (underscore). systemd returns "Unit not found". Fallback (TERM + fresh process) works but bypasses systemd lifecycle.

### Pattern 25: Escalation Dedup Suppresses Re-Escalations
Engine prints "Outbox message already exists (dedup)" for revenue, oliabo_signups, and other recurring alerts. Brian receives only the first escalation; subsequent cycles are silently dropped. Root cause: dedup keyed on `(agent, message_text)` without time window.

### Pattern 26: `msv-enrich-tracker.service` Dead
`systemctl list-units` shows `msv-enrich-tracker.service  loaded  inactive  dead`. This service writes MSV metrics to `pipeline_metrics`. When dead, `pipeline_metrics` freezes, causing false-low throughput alerts despite healthy workers.

## Alert State After Run

- **19 of 20** active alerts acknowledged
- **1 unacknowledged:** `email_engagement.email_engagement_hour` (no reaction handler)
- **Zero new alerts** in the last 10 minutes
- **Escalation dedup** prevented re-escalation of 6 persistent root-cause alerts

## Verified Live State

| Component | State | Evidence |
|-----------|-------|----------|
| MSV scrapers | 28 systemd units active | `sudo systemctl list-units \| grep msv-scraper@` |
| Vera worker | PID 6211 alive | `ps aux \| grep vera_enricher.py` |
| MSV enrich tracker | dead | `systemctl list-units \| grep msv-enrich-tracker` |
| Email pipeline | stalled | 4,470 `outreach.queue` rows, no `outreach_sender.py` daemon |
| Oliabo leads | flowing | 250 leads/hr in `lead_scraper.oliabo_leads` |
| Revenue pipeline | frozen since Aug 1 | `MAX(updated_at)` on `dealsdesk.deal_pipeline` = Aug 1 |

## Root Cause Clusters

1. **Email pipeline stall** → cascades to zero `emails_sent_hour`, zero `email_engagement_hour`, zero oliabo_signups, zero revenue
2. **MSV enrich tracker dead** → `pipeline_metrics` stale → false-low `msv_lookup_throughput` and `vera_throughput`
3. **Vera unit name bug** → restart falls back to manual process spawn instead of systemd
4. **Escalation dedup too aggressive** → Brian sees first alert but not recurring confirmations
