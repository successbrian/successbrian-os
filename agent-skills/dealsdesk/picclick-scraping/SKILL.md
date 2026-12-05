---
name: picclick-scraping
description: Use when scraping PicClick (eBay mirror) for listings.
version: 1.0.0
author: Altair
tags: [picclick, ebay, scraping, dealsdesk, seller-blacklist, dropdown-scam, hardware]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# PicClick Scraping

PicClick is an eBay mirror: the same eBay items, and the seller shown is the SAME
eBay username. It is a working alternative source when the eBay Browse API quota is
exhausted (the API burns out mid-day). Treat PicClick and eBay sellers as one shared
identity — never maintain a separate PicClick blacklist.

## Key facts

- Seller == eBay username. Enforce the same canonical blacklist
  (`ecosystem_central.public.seller_blacklist`, unique on `seller`) for both.
- A seller banned on eBay is auto-blocked on PicClick and vice versa.

## Search-page price extraction (VERIFIED Sep 2026)

Search pages do NOT reliably expose `itemprop="price"` — grep for it returns
nothing. The working pattern: find anchor hrefs ending in `-<9+ digit itemid>.html`,
then take the first `$X.XX` in the ~600 chars AFTER that anchor as its price.
Prices alone are meaningless (a $60 8GB lot vs a $250 64GB kit both parse as
"$" lines); you MUST pair title -> price.

Use the bundled script `scripts/picclick_price_search.py`:

    python3 scripts/picclick_price_search.py "32GB DDR4 2666 UDIMM"
    python3 scripts/picclick_price_search.py "HP ProDesk 400 G7 i5-10500"

Search pages return 200 with no cookie; only detail pages need `lasturl` (below).

## Price-check discipline (learned Sep 2026)

PicClick is the authoritative source for used-enterprise/eBay *street* price —
NOT model memory, NOT Amazon list price. Never quote a RAM/SSD/box price from
recall; run a PicClick search first. Amazon "list price" for commodity
DDR4/SODIMM is routinely 2-3x real street/used value (third-party anchor
pricing) — an Amazon number is not a part's worth. (Session Sep 12: quoted
"$50-60 for 64GB DDR4" from memory; real PicClick showed $227-250. Model
memory on commodity RAM prices is unreliable.)

### BUILD PLAN PRICES ≠ MARKET PRICES (learned Sep 19 2026)
Build plans (x79_cluster_build_plan, deal_sourcing, etc.) contain PLANNING
estimates that may be wildly off from actual market prices. ALWAYS cross-check
plan prices against price_reference or PicClick before quoting. Observed Sep 19:
- Chassis 4U plan: $65, market: $200-650 (5-10x off)
- Tesla M40 24GB plan: $135, market: $150-200 (1.2-1.5x off)
- NVMe 2TB plan: $72, market: $199-350 (2.8-4.9x off)

Rule: Plan price + "PLANNING ESTIMATE" tag. Market price + "picclick, <date>".
Never present a plan price as a market price.

### X79 SPECIFIC — VERIFIED (Sep 19 2026)
- Brian's 4 X79 Chinese ATX boards: 4 DIMM slots per board, 64GB max (4x16GB DDR3 ECC). NOT 8 DIMM, NOT 128GB.
- Supermicro X9DR3-F boards (Nodes 5-8): 8 DIMM slots, up to 256GB. DIFFERENT hardware — do not mix specs.
- Tesla M40 24GB market range: $135-$267 (working units $150-200; avoid "for parts" listings).

### Delegated sweeps bot-block → memory-price garbage (learned Sep 16 2026)

When you DELEGATE a market-price sweep to a subagent, watch for this failure: the
subagent hits eBay bot-detection, can't get individual listings, and falls back to
"typical prices from training" — catastrophically wrong (observed 20-30x off:
subagent said "EPYC 7402P $800-1500"; PicClick showed $43-80. "GMKtec M7 Ultra
$599" was actually $749). Also watch SKU confusion: DB said "Gold 6240 $90-120"
but that was the 6240R (24C); the 18C Gold 6240 was $23-31.

Rules:
- NEVER accept a subagent's "typical"/memory price as a finding. Re-run PicClick
  yourself (`scripts/picclick_price_search.py "<query>"`) — search pages work
  without cookies; detail pages need the `lasturl` cookie.
- Amazon "search URL" links (`amazon.com/s?k=...`) are NOT product listings — a
  price attached to one is unverified.
- Distinguish same-family SKUs by core count (Gold 6240 18C vs 6240R 24C; EPYC
  "P" single-socket vs non-P dual) — prices differ wildly.

## HTML structure (what to parse)

- Seller anchor: `<a id="seller" href="/seller/{username}">{username}</a>`
- Title: `<title>... $40.00 - PicClick</title>` (title ends with price)
- Price: `<meta itemprop="price" content="40.00">`
- eBay item id: `itemId:'<numeric>'`
- Detail URL format: `/<Title-Slug>-<eBayItemId>.html`
- Search-page listing hrefs: `/...-(\d{9,}).html` (trailing numeric = item id)

## CRITICAL gotcha: `lasturl` cookie → 403 on detail pages

Search pages return 200, but **detail pages return 403** unless the request carries
the `lasturl` cookie that the search page sets. Symptom: search works, every detail
fetch fails with `HTTP Error 403: Forbidden`. This is NOT rate-limiting — it is a
session cookie requirement.

Fix: use a persistent cookie-jar opener and fetch the search page FIRST, then pass
the search URL as a `Referer` on detail requests (mirrors a real browser):

```python
from http.cookiejar import CookieJar
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124 Safari/537.36"}
_opener = urllib.request.build_opener(
    urllib.request.HTTPCookieProcessor(CookieJar()))

def fetch(url, referer=None, timeout=25):
    h = dict(UA)
    if referer:
        h["Referer"] = referer
    with _opener.open(urllib.request.Request(url, headers=h), timeout=timeout) as r:
        return r.read()

# search_html = fetch(search_url)            # sets lasturl cookie
# detail_html = fetch("https://picclick.com" + path, referer=search_url)
```

## Resolve an eBay item by numeric ID when eBay itself blocks (VERIFIED Sep 26 2026)

When all you have is an eBay item number (e.g. `318903517832`) and eBay's own
item page returns 403 / "Error Page" to both the browser tool and urllib, resolve
it through PicClick:

1. Search the ID: `fetch("https://picclick.com/?q=<itemid>")` — returns 200, sets cookie.
2. Extract the detail slug from the one matching anchor:
   `href="(/[^"]*-<itemid>\.html)"` → `/25-USB-30-to-SATA-External-Hard-Drive-318903517832.html`.
3. Fetch the detail page WITH `referer=search_url` (see `lasturl` gotcha below).
4. Read `<title>... $5.49 - PicClick` for title+price, `itemprop="price" content="..."`,
   and `id="seller" href="/seller/{username}"` for the seller.

A search by item ID returns ~1 anchor (the item itself), so the slug is unambiguous.

## Dropdown-scam detection — title-only parity

eBay's authoritative dropdown-scam signal is the itemId `v1|<base>|<variant>` flag
(variant != 0). PicClick exposes only the plain numeric id, so **title-only detection
must be conservative**:

- FLAG: 3+ distinct capacities ("4GB 8GB 16GB 32GB"), 2+ explicit `E5-xxxx` CPU
  models, or a slash-separated config list ("E5-2690V2/2695V2").
- DO NOT flag a premium part name alone (a lone "Tesla M40" is a legit listing).
  On eBay that premium-part signal only fires AFTER the variant flag confirms
  multi-variation — so it is NOT a title-only trigger.
- The subtle premium-part scam (e.g. H11SSL-i + EPYC 7452 priced at the cheap-variant
  amount) is caught by the eBay daily hunt (`daily_dropdown_scammer_hunt.py`), which
  writes the SAME blacklist — so those sellers are auto-blocked on PicClick too.

## Scripts (production)

- `/home/dealsdesk/scripts/picclick_seller_guard.py` — blacklist enforcement + idempotent
  feedback (`ON CONFLICT (seller) DO UPDATE`). Dry-run by default; `--blacklist` to write.
- `/home/dealsdesk/scripts/picclick_component_scraper.py` — pulls RAM/HDD/SSD/NVMe/CPU/GPU
  + Gen8/9/10 servers, writes `marketplace_listings` with `source='picclick'`, dedups by
  `source_id` (no unique constraint exists on that table — dedup yourself).

## X79 Board Build Reference

See `references/x79-price-check-sep2026.md` for verified pricing on Brian's 4 X79 Chinese ATX
builds (Sep 19 2026). Key lesson: build plan prices are planning estimates, not market prices.
Always cross-check with picclick_price_search.py before quoting build plan totals.

## Classification pitfalls

- Do NOT reuse eBay's loose `is_multi_config` title-only — it false-positives on
  legit part numbers and memory speeds (e.g. "10600R", "2133MHz").
- Component classifier order matters: check SERVER (chassis model DL380p / R730 /
  PowerEdge) FIRST — a whole server even if the title lists "No HDDs" / "128GB DDR4";
  then a `part` bucket for accessories (caddy/sled/tray/rail/riser/fan/bracket/cage/
  blank/bezel/shroud/heatsink) that merely mention a server model.
- `marketplace_listings` has NO unique constraint on `url` or `source_id` (only PK on
  `id`) — `ON CONFLICT (url)` will error; dedup via a pre-loaded existing-id set.
- USB/SATA enclosures & adapter cables are commodity PERIPHERALS, not deal items —
  no flip margin, and DealsDesk shouldn't grade them. When assessing "is this relevant
  to the ecosystem," check form-factor fit against what we actually harvest: mostly 3.5"
  SAS/SATA + 2.5" SAS + NVMe. A 2.5"-only SATA-to-USB case can't take any of those, so it
  is neither a deal nor a useful bench tool (a dual-bay 2.5/3.5" toaster/dock would be).

## References

- `references/session-2026-09-11.md` — full session detail: exact classifier regexes,
  generation mapping, DB write path, verification results.
