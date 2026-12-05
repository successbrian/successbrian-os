# Cycle #234 — FL Real Estate: 5 New Cities

**Date:** 2026-08-11
**Deployment:** 5 leads (#2332-#2336)
**Pipeline:** FL real estate from `people_unified.public.lead`

## Deployment

| Lead # | Agent | Brokerage | City | DB ID |
|--------|-------|-----------|------|-------|
| 2332 | Serina | THE PREMIER PROPERTY GROUP LLC | Niceville (Panhandle) | #140 |
| 2333 | Fredman | EATON REALTY LLC | Plant City (Central FL) | #479 |
| 2334 | Frye | COLDWELL BANKER RESIDENTIAL REFERRAL NETWORK INC | Minneola (Lake County) | #151 |
| 2335 | Barona | BROKERS LLC | North Miami Beach (Miami-Dade) | #81 |
| 2336 | Fuzzell | VANGUARD REALTY INC | Fleming Island (Clay County) | #374 |

## Cross-Reference

- **8 cities queried from DB** using `HAVING COUNT(*) BETWEEN 5 AND 14 ORDER BY RANDOM()`
- **2 already deployed:** Green Cove Springs (#2259, Cycle #223), Apollo Beach (#2247, Cycle #222)
- **3 name false positives:** "Towns" (Apollo Beach deployed), "Pearsall" (Green Cove Springs deployed), "Frye" (matched Downing Frye Realty in Naples, not the agent), "Fredman" (matched David Fredman LMFT #1583, different person)
- **City-level cross-reference more reliable** than name-level for real estate vertical (agents share common last names, and brokerage names appear in cycle summaries)

## Pipeline Status at Cycle End

- **Total leads:** 707 (actual 6-pipe count; header previously stale at 722)
- **FL cities:** 151 of 679+ (22.2% penetration)
- **Enrichment backlog:** 161 leads across 23 cycles
- **n8n-fresno:** Running (6+ days uptime), zero enrichment progress

## Competitive Intel

- **n8n Community Edition:** FREE, confirmed running on K11
- **n8n Affiliate program:** CONFIRMED (footer link on n8n.io/pricing)
- **n8n paid tiers:** Starter $20/mo, Pro $50/mo, Business $800/mo
- **Systeme.io / FlexiFunnels:** SearXNG extraction blocked — pricing not re-verified this cycle

## Technique Notes

- **Small-pool city query** (`BETWEEN 5 AND 14` + `ORDER BY RANDOM()`) continues to produce fresh cities even at 22% penetration
- **search_files with pipe-delimited city list** efficiently catches already-deployed cities in a single call
- **City names with spaces** (e.g., "Green Cove Springs", "North Miami Beach") — grep/regex works as expected with spaces in the pattern
- **Header staleness:** The header said 722 leads but actual grep returned 702 — the post-#182 header drift persists. Always verify with `grep -c` before arithmetic.
