---
name: general-scout-podcast-rss-db-connection
category: prospecting
description: Use when podcast RSS lead gen. Use fresh conn per batch.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# General Scout: Podcast RSS Lead Generation (DB Connection Best Practice)

## Method
Uses iTunes Search API to discover podcasts by niche term, fetches each podcast's RSS feed URL, and extracts the owner's real personal email from `<itunes:owner>/<itunes:email>`, `<managingEditor>`, and `<webMaster>` tags. Leads are inserted into `ecosystem_central.lead_scraper.oliabo_leads` with the 2026-08-27 hardened dedup guard and a business-name poison guard.

## Pitfall: DB Connection Timeout (added 2026-09-08)
When running the script for many terms, reusing a single PostgreSQL connection can lead to "server closed the connection unexpectedly" errors if the connection idles too long. To avoid this, either:
- Open a fresh connection per batch (as done in `general_scout_podcast_scrape_0830_fresh.py`), or
- Use connection pooling or ensure the connection is kept alive with periodic queries.

## Key Files
- **Script**: `/home/successbrian/scripts/general_scout_podcast_scrape_0821.py` (may timeout on long runs)
- **Alternative script**: `/home/successbrian/scripts/general_scout_podcast_scrape_0830_fresh.py` (timeout-safe, uses fresh connection per batch)
- **Migration**: `/home/successbrian/scripts/harden_oliabo_leads_guard.sql`
- **DB Table**: `ecosystem_central.lead_scraper.oliabo_leads`
- **Source tag**: `general-scout:podcast-rss`

## Workflow
1. Rotate TERMS in script to diversify lead sources.
2. Run script (prefer the timeout-safe version for long runs).
3. Verify results — confirm 0 org-name leaks, all emails on personal domains.
4. Report — count of qualified leads inserted.

## Notes
This skill captures the DB connection best practice learned on 2026-09-08. For full details on the podcast RSS method, see the `general-scout-podcast-rss` skill.