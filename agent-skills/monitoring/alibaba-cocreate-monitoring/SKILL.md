---
name: alibaba-cocreate-monitoring
description: Watch for Alibaba CoCreate LA event early signals.
category: monitoring
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Alibaba CoCreate Early Warning Monitoring

## Trigger
Use when performing hourly ecosystem health checks or as a standalone cron job to monitor for early announcements, venue holds, partner leaks, and domain filings related to Alibaba.com CoCreate events in Los Angeles.

## Monitoring Targets

### 1. Venue & Permit Scraping
- Los Angeles Convention Center public calendar, staging requests, convention permits
- Pasadena Convention Center, major hotels (JW Marriott LA Live, etc.) for event holds
- Official LA Convention Center API or public event listing feeds

### 2. Partner & Sponsor Ecosystem
- Monitor press rooms/newsletters of major partners: Wix, Kickstarter, logistics providers (Flexport, ShipBob), payment processors (PayPal, Stripe, Adyen)
- Look for announcements of participation in upcoming summits
- Track partner blogs and press release distribution sites (PR Newswire, Business Wire)

### 3. Trademark & Domain Filings
- Watch for newly registered domains containing variations of 'cocreate', 'Alibaba', 'LA', 'Los Angeles' (e.g., cocreate2027.com, alibabacreateLA.com)
- Monitor USPTO trademark filings for 'CoCreate' and related marks
- Use domain registration feeds and trademark watch services

### 4. Integration with Redis Work Queue
- All discovered signals should be pushed as JSON messages to the Redis list 'alibaba:cocreate:alerts'
- Format: { "source": "venue|partner|domain", "timestamp": ISO8601, "title": string, "url": string, "summary": string, "priority": "high|medium|low" }
- Background workers can consume this queue to prepare outreach, affiliate strategy, or ticket procurement tasks

## Implementation Notes
- Run this check as part of the existing ecosystem-monitoring cron (hourly) or as a dedicated cron job
- Use a combination of web_search, web_extract, and targeted API calls
- Store last-seen IDs/hashes to avoid duplicate alerts
- Alert severity: high for official ticket/venue announcements, medium for partner leaks, low for domain speculation

## Pitfalls

### crt.sh Returns Non-JSON (HTML Error Pages)
Certificate transparency queries to crt.sh frequently return HTML (charset=UTF-8) instead of JSON, producing `Non-JSON content-type` warnings and zero domains extracted. This is a crt.sh rate-limiting/inventory issue, not a script bug. The script checks `content-type` before parsing and skips non-JSON responses gracefully. Do NOT treat CT log misses as failures — check the monitor summary line for `new_alerts: 0` vs actual errors.

### Python Dependencies in Cron
The monitor requires `redis` and `requests` Python modules. In this environment, system `python3` (3.11.14) has both pre-installed — verify with `python3 -c "import redis, requests"` before scheduling. If either import fails in a fresh cron environment, install with `pip3 install redis requests`. The Hermes venv Python (`/home/successbrian/.hermes/hermes-agent/venv/bin/python3`) triggers the terminal lifecycle guard (embedded null byte error) — always use system `python3` directly: `python3 /home/successbrian/scripts/alibaba_cocreate_monitor.py`.

### Redis Queue Target
Alerts are pushed to `master_work_queue` (priority 8-10) per the cron invocation spec. The skill template references `alibaba:cocreate:alerts` — verify which queue is active in your deployment before building consumers. Monitor status is tracked in Redis hash `alibaba_monitor:status` with keys `last_run`, `total_alerts_checked`, `new_alerts`, `next_run`.

## References
- See `references/venue-sources.md` for LA Convention Center API endpoints
- See `references/partner-list.md` for known CoCreate sponsors and partner press rooms
- See `references/domain-watch.md` for domain registration monitoring services
- See `references/crt-sh-behavior.md` for crt.sh response quirks and debugging