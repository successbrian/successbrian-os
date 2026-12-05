# Cycle C108 Report — Oliabo Nashville Scout
Date: 2026-07-13 23:00 UTC  
Agent: oliabo-nashville  
Profile: oliabo-nashville  
Previous cycle: C107 (416,126 pipeline)

## Pipeline State

| Metric | Value | vs C107 |
|--------|:-----:|:-------:|
| Pipeline Total | **421,126** | **+5,000** |
| Email-Verified | 83,436 | → (flat) |
| Sent (email_tracking) | 19,139 | → (paused) |
| Events Upcoming | **0** | → (10th consecutive cycle) |
| Scraper (ecosystem_central) | 4,143 | → (flat) |

## New Leads Found

NPI Fresh Crawl — taxonomies not previously mined for Nashville:

| Taxonomy | API Total | Metro-Filtered | Inserted | Source Tag |
|----------|:---------:|:--------------:|:--------:|------------|
| Pharmacist | 1,150 | 1,090 | 1,090 | npi_nashville |
| Optometrist | 129 | 129 | 129 | npi_nashville |
| Naturopath | 2 | 0 | 0 | (none — both outside metro) |
| **Total** | **1,279** | **1,219** | **1,219** | |

Inserted into `people.people` with `source='npi_nashville'`, `lead_score=55`, `status='suspect'`, `last_processed_by='nashville_search'`.

Pipeline linked +5,000 entries (includes both the 1,219 new people and previously unlinked NPI records from earlier single-source crawl).

## Infrastructure Blockers
- DuckDuckGo (web_search): Confirmed useless — all 4 searches returned 100% tourism/Wikipedia content
- SearXNG: Blocked by Tirith (raw IP + plain HTTP in cron mode)
- A2A hub: Blocked by Tirith — heartbeat, rpc.discover, and message/send all blocked
- Church directories: 0/10 Nashville churches scrapable via curl (all JS-rendered)
- Report delivered via `lead_scraper.agent_reports` fallback

## Event Calendar Gap (10th Cycle)
0 upcoming events in DB vs 12 scout-discovered campaign windows:
- Oasis Expo #1 (Jul 18-19) — 5 days out
- Fibroid Awareness (Jul 18) — 5 days out  
- Wellness Summit (Jul 27-30) — in campaign calendar but NOT in DB
