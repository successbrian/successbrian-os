# 2026-09-04 eBay Quota Cycle — Session Detail

## Date: Sep 4, 2026 ~22:40 CDT

## Context
25 critical ref tags were sitting unanswered, many claiming "DealsDesk DEAD" and "eBay quota exhausted."
User reframed: eBay quota resets at 00:00 Pacific (not UTC), burns out in ~12 hours, and the "downtime"
is actually the prime window for alternative sourcing.

## Key Findings

### eBay API is NOT broken
- Direct test: `python3 -c "..."` querying eBay Browse API returned 5 results for "x99 dual motherboard"
- Price lookup: `Samsung 870 EVO 4TB` open box = $109.99
- The `ebay_search()` function in `dealsdesk_agent.py` handles 429 correctly:
  - errorId 2001 = daily quota exhausted → pauses until next UTC midnight (correct)
  - Retry-After header = transient rate limit → backoff + retry (correct)

### The real issue: TRACKED list too narrow (23 items)
- Agent was running cycles scanning 23 keyword searches
- Most searches returned accessories/enclosures/parts, not actual hardware
- BLOCKLIST caught most results (I/O shields, backplates, tray stickers)
- Expanding to 38 items immediately produced 14 new finds in cycle #1

### New TRACKED items added (Sep 4)
1. Samsung 870 EVO 4TB (max $250, priority 1)
2. Samsung PM1643 4TB (max $300, priority 1)
3. Intel D7-P4510 4TB (max $250, priority 1)
4. Micron 5300 4TB (max $250, priority 2)
5. Dell 4TB SSD extract (max $200, priority 2)
6. HP 4TB SSD extract (max $200, priority 2)
7. Generic 4TB 2.5 SATA SSD (max $200, priority 2)
8. Dell R740 (max $150, priority 1)
9. Dell R640 (max $120, priority 2)
10. Dell R730 (max $100, priority 2)
11. Dell R440 (max $80, priority 2)
12. HP DL360 G10 (max $150, priority 1)
13. HP DL380 G10 (max $150, priority 2)
14. HPE DL360 G9 (max $80, priority 2)
15. HPE DL380 G9 (max $80, priority 2)

### 4TB 2.5" SSD market snapshot (Sep 4, 22:50 CDT)
Best actual SSD deals found:
- $109.99 Open box — Samsung 870 EVO 2.5" 4TB SATA III (MZ-77E4T0)
- $345.00 Used — Samsung 870 EVO 4TB (MZ-76E4T0) 88% health
- $479.00 Used — Samsung PM1643 3.84TB SAS 2.5" (enterprise)
- $189.99 For parts — Intel D7-P4510 4TB NVMe U.2 (BROKEN — not working)

### Alternative sourcing pipeline status
The `scan_cycle()` function already calls 6 subprocess-based discovery steps:
- jawa.gg (wholesale refurbished)
- Wholesale pallets (B-Stock, Liquidation.com, DirectLiquidation)
- Craigslist RSS (24 cities)
- Vendor enrichment (reputation scoring)
- Cross-channel comparison (arbitrage detection)
- Arbitrage engine

**Problem:** vendor_discovery table last updated July 26 — 6 weeks stale. These subprocess calls
are likely failing silently (60s timeout, errors logged but not escalated).

### Cycle timing
- CYCLE_S = 900 (15 min between cycles)
- SCAN_INTERVAL_S = 3600 (full scan every hour)
- The main_loop runs scan_cycle() then sleeps 900s, checking for 1 hour before next full scan

## Action taken
1. Expanded TRACKED list from 23 to 38 items in `/home/dealsdesk/dealsdesk_agent.py`
2. Added 15 new tracked items (7 SSD variants, 8 server models)
3. Restarted dealsdesk-agent service (PID 6730)
4. Verified: cycle #1 found 14 new listings, snipe alerts sent

## Remaining gaps
- vendor_discovery stale (Jul 26) — subprocess timeouts need investigation
- arbitrage_opportunities table has 0 entries — cross_channel_comparator not producing
- 25 critical ref tags still unanswered — mostly false alarms about "dead" pipeline
