---
name: hardware-market-sweep
description: Research hardware prices across e-commerce platforms.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Hardware Market Price Sweep

Use when researching current market prices for hardware (mini PCs, servers, CPUs, motherboards, RAM, storage) across public e-commerce platforms.

## When to Use
- User needs current prices for specific hardware specs across platforms
- Building a fleet of servers/mini PCs and need pricing data
- Looking for deals on used/refurbished server hardware
- Comparing specs vs price across platforms

## Target Platforms & Access Quality

| Platform | Access | Notes |
|----------|--------|-------|
| Amazon | **Good** | Navigate to `https://www.amazon.com/s?k=QUERY&rh=n%3A541966`. Product data in accessibility tree snapshots. |
| eBay | **Inconsistent** | Xeon CPU searches work; EPYC/Supermicro often blocked by bot detection. |
| AliExpress | **Poor** | Not directly accessible via tools. |
| Newegg | **Poor** | Search not accessible via tools. |
| jawa.gg | **Good** | Navigate to `/shop/search?q=QUERY`. Mostly gaming PCs; filter for server/workstation categories. |
| Facebook/Craigslist | **N/A** | Not accessible. Skip and note limitation. |

## Recommended Workflow

1. **Start with Amazon** — `browser_navigate` to search URL. Best coverage for mini PCs and server hardware.
2. **Try eBay for CPUs/boards** — `https://www.ebay.com/sch/i.html?_nkw=QUERY&_sacat=0`. May hit bot detection.
3. **Try jawa.gg** — for used market.
4. **If web_search returns irrelevant results** (cars, Wikipedia, etc.) — navigate directly to platform URLs. Do not trust web_search for hardware pricing.
5. **Parse Amazon snapshots** with `execute_code` + Python regex for product names and prices.
6. **Compile structured output** as JSON + Markdown with price tiers, specs, source URLs.

## Pitfalls

- **eBay sidebar price distribution is a primary data source** (confirmed Sep 17 2026): When eBay search works, read the sidebar inventory graph (price-range histogram in filter panel) for price distribution without scraping individual listings. 64GB DDR5 SODIMM on Sep 17: 32 total 64GB module listings, 226 at $900-1000, 536 at $1000-1500. Read from browser snapshot alone.
- **GMKtec URL rot** (Sep 17 2026): Product pages can 404 (e.g., `/products/gmktec-k12-mini-pc-amd-ryzen-7-h255` returned 404) while the product is still actively listed on the collection page at full price. Always navigate to `/collections/mini-pc` first, then click through for specs. Check for "Price increase coming soon" banner (active on GMKtec Sep 17).
- **web_search returns garbage for hardware queries**: Backend frequently returns irrelevant results. Always verify via direct platform navigation.
- **eBay bot detection**: EPYC Rome, Supermicro searches often blocked. Xeon searches typically work.
- **Amazon "mini PC" ambiguity**: May include gaming mini PCs without server NICs. Use "server mini PC" or model names.
- **Amazon in headless/cron contexts**: Without residential proxies, Amazon returns "Sorry! Something went wrong" bot-detection pages (confirmed Sep 18 2026 cron session). Fallback: manufacturer sites (gmktec.com, firebatpc.com) for MSRP + DB price_reference for market data. NEVER trust web_search for hardware pricing regardless.
- **Snapshot parsing**: browser_navigate returns accessibility trees, not raw HTML.
- **Spec verification**: OCuLink, 2.5GbE, M.2 counts may not be in search snapshots.
- **RAM type**: EMMC at "64GB" is NOT upgradeable RAM. Flag this distinction.

## Supporting Files
- `references/ecommerce-search-patterns.md` — Quick reference for parsing e-commerce accessibility trees and platform quirks
- `references/ebay-sidebar-price-distribution.md` — How to read eBay sidebar inventory graphs for price data without scraping
