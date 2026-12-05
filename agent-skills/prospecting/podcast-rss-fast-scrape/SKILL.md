---
name: podcast-rss-fast-scrape
category: prospecting
description: "Podcast RSS fast-scrape: 8 terms, limit=10, under 60s."
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Podcast RSS: Fast-Scrape Configuration (2026-08-30)

## The Problem
Standard podcast-RSS config (20-40 terms, RESULT_LIMIT=25) times out in cron. Full runs exceed 600s and get killed.

## The Solution: Fast-Scrape Pattern

**Target:** Complete in under 60 seconds.

| Parameter | Standard | Fast-Scrape |
|---|---|---|
| Terms per run | 20-40 | 8-10 |
| RESULT_LIMIT per term | 25 | 10 |
| Artificial delays | SEARCH_DELAY=0.3s, FEED_DELAY=0.2s | None |
| Expected runtime | 5-10 min | ~30s |
| Podcasts checked | 400-800 | 60-100 |
| Expected new inserts | 5-20 | 5-15 |

## Verified Working Configuration

**Script:** `/home/successbrian/scripts/general_scout_podcast_fast_0830.py`

```python
TERMS = [
    "diesel mechanic podcast",
    "heavy equipment operator podcast",
    "hunting lodge podcast",
    "taxidermy podcast",
    "beekeeping podcast",
    "off grid living podcast",
    "solar panel installation podcast",
    "wind energy podcast",
]

ITUNES_SEARCH_URL = "https://itunes.apple.com/search"
RESULT_LIMIT = 10
FEED_TIMEOUT = 10
# NO SEARCH_DELAY, NO FEED_DELAY
```

## Results (2026-08-30 verified)
- Podcasts checked: 77
- Feeds with email: 17
- Unique personal emails: 13
- Business-name rejected: 4
- **New leads INSERTED: 7**
- Runtime: ~32 seconds
- DB verification: personal domains only, zero business-name leaks, zero duplicates

## Workflow

1. Create fast-scrape script — copy from above, change TERMS
2. Run with timeout=600
3. Verify DB inserts with the CURRENT_DATE query
4. Run ad-hoc Python checks (personal domain, business-name guard, dedup)

## Design Rules
1. RESULT_LIMIT=10 max
2. No artificial delays
3. 8 terms sweet spot
4. Always verify DB insert count matches script output
5. Rotate niches — same terms twice = 0 new leads

## Support Files
- references/aug30-fast-run-design.md — session log, niche list, verification queries, 7-lead results
