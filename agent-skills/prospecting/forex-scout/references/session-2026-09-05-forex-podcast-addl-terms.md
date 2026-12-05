# Forex Scout — Sep 5, 2026 Afternoon Session

## Summary
Ran forex prospecting as a scheduled cron job after Reddit/Twitter/YouTube confirmed blocked and YouTube API quota-exhausted. Show HN script bug fixed and verified. Podcast RSS across 11 search terms yielded 8 new quality prospects.

## Source Status
- ❌ Reddit r/Forex — HTTP 403 (Cloudflare JS challenge)
- ❌ Twitter/X — HTTP 301 (login wall)
- ❌ YouTube web scraping — HTML structure changed Aug 28
- ❌ YouTube Data API v3 — HTTP 429 (quota exhausted)
- ✅ Show HN via HN Algolia — ran, 0 new prospects (all existing in DB — source healthy but spent)
- ✅ Podcast RSS via Apple Podcasts itunes:owner — productive (8 new prospects)

## Show HN Fix (show_hn_forex_scout.py)
Two bugs fixed:
1. `is_forex_repo()` — REJECT_REGEX and AMBIGUOUS_REJECT were commented out (lines 164-167). Non-forex repos passed pre-filter.
2. `process_repo()` — when description was empty, code set `pass_keep=True` and bypassed `is_forex_repo()` entirely. Now returns `[]` (reject) when no description.

**Verification:** `scripts/verify_show_hn_fix.py` — 8/8 assertions passed. `py_compile` clean.

## Show HN Run
- 87 repos processed across 10 queries
- 0 new prospects — all emails already in DB (deduplication working correctly)
- This indicates source currency, not source failure

## Podcast RSS Runs (11 search terms)

| Term | Prospects Found | DNS-Resolved | New to DB |
|------|-----------------|--------------|-----------|
| forex trading | 8 | 7 | 1 (Nikhil Joshy — already in DB) |
| mt4 trading | 12 | 12 | 3 (Cam Hawkins existing, Kalu Aja existing) |
| forex strategy | 12 | 12 | 0 (all in DB from prior sessions) |
| fx trading | 1 | 1 | 0 (Kimi — single name only) |
| currency trading | 3 | 2 | 0 (Alfonso Peccatiello already in DB) |
| swing trading | 3 | 3 | 1 (Carter Farr — NEW) |
| trading psychology | 4 | 4 | 0 (Sarah Banwart already in DB) |
| the trading channel | 9 | 7 | 3 (Akil Stokes, Matthew Flaten, Mohamed Hassan — NEW) |
| mt5 trading | 12 | 12 | 2 (Abiola Aduragbemi, Kasper Ether — NEW) |
| forex education | 5 | 5 | 2 (Ntombi Malatsi, Harsh Jain — NEW) |
| algorithmic trading | 0 | 0 | 0 |
| prop trading | 4 | 4 | 0 (all brand/role-email) |

**Total new prospects inserted: 8**

## Inserted Prospects (IDs 288675880–288675887)

| ID | First Name | Last Name | Email | Podcast Source |
|----|-----------|-----------|-------|----------------|
| 288675880 | Carter | Farr | carterfarr42@gmail.com | swing trading |
| 288675881 | Akil | Stokes | akil.lateef@yahoo.com | the trading channel |
| 288675882 | Mohamed | Hassan | mohamed.hassan.aboud@gmail.com | the trading channel |
| 288675883 | Matthew | Flaten | matthewflaten@gmail.com | the trading channel |
| 288675884 | Ntombi | Malatsi | ntombimalatsi@learnfxtrading.net | forex education |
| 288675885 | Abiola | Aduragbemi | abiolaaduragbemiaa@gmail.com | mt5 trading |
| 288675886 | Harsh | Jain | harshjaindigital@gmail.com | forex education |
| 288675887 | Kasper | Ether | kasper.ether@gmail.com | mt5 trading |

## DB Verification
All 8 prospects verified via SQL JOIN of people.people + people.emails. Total forex-scout count: 3,003 (was 2,995, +8). created_date backfilled with NOW().

## Key Learnings
1. **Cross-search-term email pre-check is critical** — the same podcast appears under multiple search terms. Always batch-pre-check emails via `SELECT ... WHERE lower(email) = ANY(ARRAY[...])` before 3-call INSERT to avoid redundant person-inserts.
2. **mt5 trading and forex education are high-yield** search terms not previously documented.
3. **the trading channel** yields real trader names (Akil Stokes is a known trading educator).
4. Show HN script bug fix verified — the `pass_keep=True` bypass was the primary cause of junk inserts.
5. Podcast RSS is now the most reliable forex prospecting source — Apple Podcasts requires creator email verification.
