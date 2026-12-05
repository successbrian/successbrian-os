---
name: deal-sourcing-cycle
description: "24h multi-channel sourcing: eBay then alternatives."
trigger: "eBay daily quota exhausted (errorId 2001)."
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Deal-Sourcing Cycle: 24-Hour Multi-Channel Sourcing

## Core Principle
The eBay Browse API daily quota is exhausted predictably within ~12 hours each day. This is a
planned constraint, not a failure. The ecosystem should maximize total daily deal discovery by
sourcing across multiple channels, with eBay burning capacity in the first 12 hours and alternative
channels taking over for the remaining 12 hours.

## The Two-Block Daily Cycle

### Block 1: eBay Collection Phase (00:00 to 12:00 PT)
- eBay API quota resets at 00:00 Pacific.
- Burn the ~2000 call budget aggressively on high-margin categories:
  servers, GPUs, enterprise networking, workstations, storage arrays, telecom gear.
- Prioritize searches likely to return undervalued enterprise hardware.
- This is the primary sourcing window — all eBay-based scrapers and graders run here.

### Block 2: Alternative Sourcing Phase (12:00 to 00:00 PT)
When eBay quota is exhausted, pivot sourcing to:
- **Craigslist** — local liquidations, business closures, IT departments clearing out gear.
- **Pallet liquidation** — QuickLotz, B-Stock, Direct Liquidation (retail overstocks).
- **Server recycling channels** — track companies doing data center decommissioning.
- **Retail dumps** — Best Buy, Staples, Office Depot clearance; returned/refurbished gear.
- **Facebook Marketplace / Marketplace groups** — local IT equipment, business closures.
- **LinkedIn posts** — IT managers posting about gear they are offloading.
- **Amazon (via price-tracker mirrors, NOT direct scrape)** — there is no "PicClick for Amazon";
  use CamelCamelCamel (free scrape) or Keepa (paid API) for per-ASIN price history. See
  `references/amazon-price-sources.md` for the full source landscape (incl. PA-API 5.0's 3-sale gate).

### Analysis Window (runs continuously, peaks during Block 2)
Use the hours when eBay API is exhausted for:
1. **Data analysis**: what did we capture today? What categories performed? What missed?
2. **Gap analysis**: what components are we NOT tracking? Are servers being dumped somewhere we are not looking?
3. **Competitive intel**: who is giving away Gen 10 servers? Who has inventory we can acquire?
4. **Scoring refinement**: tune the grading model on today's data — improve recall and precision.

## Diagnosing "Pipeline Dead" Alerts (Sep 2026 refinement)
Not every "0 new finds" alert means the pipeline is broken. Before escalating:

1. **Check the eBay API directly** — the `ebay_lookup.py` cache layer and `ebay_search()` function
   in `dealsdesk_agent.py` have a 429 handler that distinguishes:
     - HTTP 429 with errorId 2001 = daily quota exhausted → planned downtime, NOT a bug
     - HTTP 429 with Retry-After header = transient rate limit → backoff + retry
     - Any other error = investigate
2. **Verify the TRACKED list is current** — if searches return 0 hits, the keyword list may be
   too narrow or blocked terms may match legitimate results. Test a manual search via
   `python3 /home/dealsdesk/ebay_lookup.py "search terms here"`.
3. **Check vendor_discovery freshness** — `select search_engine, count(*), max(discovery_date)
   from vendor_discovery group by search_engine` will show if alternative sources are stale
   (Jul 26 was the last update before Sep 4 in production).
4. **Look before you leap on alerts** — the 25 "critical" ref tags on Sep 4 included many
   false alarms: a healthy agent scanning 23 items that found 0 new finds was NOT "DEAD,"
   it was under-specified. Expanding TRACKED from 23 to 38 items immediately produced 14
   new finds including snipe-worthy 4TB SSDs.

## Alternative Sourcing Pipeline (already wired in dealsdesk_agent.py)
The agent already calls these every `scan_cycle()`:
- `run_jawa_gg_discovery()` — calls `/home/dealsdesk/scripts/price_trackers/jawa_gg_scraper.py`
- `run_wholesale_pallet_discovery()` — calls `wholesale_pallet_finder.py` (B-Stock, Liquidation.com, DirectLiquidation)
- `run_craigslist_discovery()` — calls `craigslist_scraper.py` (24 US cities via RSS)
- `run_vendor_enrichment()` — calls `vendor_enrichment.py` (vendor reputation scoring)
- `run_cross_channel_comparison()` — calls `cross_channel_comparator.py` (buy/sell arbitrage detection)
- `run_arbitrage_detection()` — calls `arbitrage_engine.py` (cross-platform profit opportunities)

**PITFALL:** All of these use `subprocess.run(..., timeout=60)` — they silently swallow errors.
If a source fails, the agent logs an ERROR but the cycle continues. Check the database for
stale entries in `vendor_discovery` and `arbitrage_opportunities` to detect silent failures.

## eBay Quota Reset Time
- eBay resets the daily quota at **00:00 Pacific** / 05:00 UTC (not midnight UTC as some alerts claim).
- The `_utc_midnight_ts()` function in `dealsdesk_agent.py` correctly computes the next UTC
  midnight, which aligns with eBay's Pacific-based reset window.
- The 429 handler sets `_ebay_daily_exhausted_until` to that timestamp and short-circuits all
  eBay searches until reset — this is correct behavior, not a bug to fix.

## Key Insight
The "dead" 12 hours are the most valuable — they are when the ecosystem should be doing work
that eBay-dependent agents cannot: crawling Craigslist, monitoring liquidation sites, doing deep
analysis. Schedule alternative sourcing agents to run precisely during Block 2. Use the hours when
eBay API is exhausted for: data analysis, gap analysis (what components are we NOT tracking?),
competitive intel (who is giving away Gen 10 servers?), and scoring refinement.

## Dropdown Scam Detection (CRITICAL — Sep 2026)
eBay sellers list "Open Pack" or multi-capacity LOT SKUs at the price of the smallest variant.
The title says "4TB" but the actual price is for 250GB/500GB. The eBay Browse API returns the
base price and gives no signal about variant pricing. You MUST validate price-vs-capacity.

**PITFALL:** The eBay search API does not expose dropdown variant prices. If the title mentions
a capacity (e.g. "4TB") and the listed price is below the realistic floor for that capacity,
the listing is almost certainly a dropdown scam — the seller shows a low price for a different
variant.

**PITFALL 2:** Multi-capacity "Open Pack" or "LOT" listings (e.g. "250GB 500GB 1TB 2TB 4TB 8TB")
list a price for the smallest variant. If price is below the floor for the highest capacity claimed, flag it.

**PITFALL 3:** TRACKED max_price thresholds must reflect real market pricing, not wishful thinking.
A Samsung 870 EVO 4TB retails for $379-425 used. Setting max_price=250 would filter out ALL real
deals and only catch scams. After Sep 4 adjustment: max_price=325 for Evo 4TB (catches real deals
at ~50% off, filters scams below $280). See `references/dropdown-scam-detection.md` for the full
price floor table and integration pattern.

The `detect_dropdown_scam()` function in `dealsdesk_agent.py` implements both checks. It runs
AFTER BLOCKLIST and is_accessory() but BEFORE the max_price threshold in `scan_cycle()`.

## References
- `references/2026-09-04-ebay-quota-cycle.md` — session transcript documenting Brian's reframing
  of eBay quota exhaustion from "critical alert" to "planned daily constraint."
- `references/2026-09-04-tracked-expansion.md` — details of expanding TRACKED from 23 to 38 items,
  including new 4TB 2.5" SSD and Gen 10 server categories.
- `references/dropdown-scam-detection.md` — eBay dropdown scam detection filter: capacity-vs-price
  mismatch + multi-capacity LOT heuristic. Includes price floor table and test cases.
- `references/amazon-price-sources.md` — Amazon pricing sources (CamelCamelCamel, Keepa, PA-API 5.0):
  no "PicClick for Amazon"; mirror/ASIN-tracker route vs direct scrape bot-risk.
