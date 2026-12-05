---
name: procurement-pipeline
description: Hardware buying. Inventory-to-eBay-to-deal pipeline.
version: 1.0.0
tags: [procurement, pricing, scraping, dealsdesk, inventory]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Procurement Pipeline

Links inv_inventory needs → procurement_targets → scraper_targets → DealsDesk sourcing.

## Trigger
Use when: logging new hardware needs, running pricing scrapes, checking what's needed for builds, or syncing procurement state.

## Architecture

```
inv_inventory (status='needed')
       │
       ▼  procurement_sync.py (daily cron)
procurement_targets ←── search_terms, target_price
       │
       ▼
scraper_targets (platform=ebay, active=true)
       │
       ▼  eBay scrapers
pricing_history ←── price_usd, source, url
       │
       ▼  A2A notification
DealsDesk
```

## Tables (ecosystem_central — **`public` schema**)

All procurement tables live in the `public` schema, NOT `altair`. Use `public.procurement_targets` or omit the schema prefix entirely.

| Table | Schema | Purpose | Key Columns |
|-------|--------|---------|-------------|
| `procurement_targets` | public | What we need — linked to inv_inventory | id, component_name, target_price, max_price, priority, status, current_market |
| `scraper_targets` | public | eBay search strings per target | procurement_id, search_query, platform, active |
| `pricing_history` | public | Price tracking over time | id, procurement_id, price_usd, source, url, **captured_at** (NOT fetched_at) |
| `price_history` | public | Simpler price log (no procurement FK) | id, item_name, price, source, **checked_at** |

**Critical:** `pricing_history` uses `captured_at`, not `fetched_at`. `price_history` uses `checked_at`.

## Sync Script

`/home/successbrian/scripts/procurement_sync.py` — idempotent. Run manually or via daily cron (06:00).

```bash
python3 /home/successbrian/scripts/procurement_sync.py
```

Output: count of new targets + scraper configs, grouped summary of active needs.

## Logging New Needs

```sql
INSERT INTO inv_inventory (status, condition, notes, build_id)
VALUES ('needed', 'new', '32GB DDR4-2666 non-ECC for ProDesk', <build_id>);
```

The sync script auto-detects component_type and generates search_terms from notes.

## Scraper Integration

```sql
SELECT st.search_query, st.filters, pt.component_type, pt.max_price
FROM scraper_targets st
JOIN procurement_targets pt ON st.procurement_id = pt.id
WHERE st.active = true AND pt.status = 'searching';
```

Log results: `INSERT INTO pricing_history (procurement_id, price_usd, source, url) VALUES (...);`

## Deal Grading

Brian's canonical discount grading (Aug 2026 — see `brian-hardware-prefs` for full detail):

| Grade | `discount_pct` range |
|-------|---------------------|
| **Insane** | 70% – 99.99% |
| **Steal** | 50% – 69.99% |
| **Deal** | 10% – 49.99% |
| **Archived** | < 10% (not active) |

When `current_market` is set, compare to `target_price`:
- 30%+ below target = **BUY_NOW**
- 10-30% below = **WATCH**
- Within 10% = **HOLD**
- Above target = **WAIT**

## Infrastructure Ranker (`rank_infra.py`)

`/home/successbrian/.hermes/profiles/dealsdesk/scripts/rank_infra.py` is the recurring cron that scores eBay GPU/server listings for Brian's inference fleet. Runs from DealsDesk's profile dir but writes to the shared `ecosystem_central` DB.

```bash
cd /home/successbrian/.hermes/profiles/dealsdesk/scripts && python3 rank_infra.py --all-pending --min-score 30
```

- **Input:** `public.marketplace_listings WHERE scraped_via = 'infra_sourcing'` (NOT a separate `infra_sourcing` table — the "infra_sourcing listings" log line is a filter on `marketplace_listings`).
- **Output:** `public.infra_rankings` (17 cols: listing_id, score, recommendation, workload_fit/continuity/completeness/power/strategic_unblock/risk/resale sub-scores, missing_components ARRAY, est_total_cost, primary_workload, strategic_tags_matched, risk_flags, `ranked_at` timestamptz). Each run rewrites the current batch — check `ranked_at` to see when the last full run landed; a 3-day gap with 46 fresh rows vs 6 stale is the tell that the ranker was NOT running recently.
- **Recommendations:** BUY / HOLD / SKIP. Primary workload is what the card is scored FOR (e.g. "P0 GPU Inference (vLLM)").

**CRITICAL — the continuity-score trap (Aug 2026):** the ranker's `platform_continuity_score` bonus can push 6GB cards ABOVE 12GB/16GB cards of the same model. In one run all 7 top scores (91) were RTX A2000 **6GB** ("platform match"), while 12GB A2000 and Tesla T4 16GB sat at 83 ("platform FRAGMENTATION"). For **vLLM inference, VRAM is the binding constraint, not platform continuity** — 6GB caps you at ~3B-param models, 12GB handles 7B, T4 16GB is best VRAM-per-dollar. When interpreting ranker output for GPU-inference buys, sort by VRAM + $/GB first and treat the continuity bonus as a tiebreaker, never the primary signal. Do NOT parrot the score order into a BUY recommendation without this override.

**Deal-tier hierarchy** on `marketplace_listings.deal_tier` (best→worst): "Steal" / "Dropped" (high-value, price-drop flagged) > "A" > "C" > unset. "Dropped" ≠ bad — it flags a price drop, often the best live deal.

**Missing-component signal:** every GPU listing scoring high still carried `missing_components = ["Compatible host server with PCIe x16 + power"]`. These cards are 70W slot-powered (no external power cable needed) but need a FREE PCIe x16 slot. Brian's DL380 Gen8s already run 2 GPUs each — confirm spare-slot headroom before acting on BUY flags, or you'll have cards with nowhere to go.

## Mini PC Spec Tracker (Aug 2026 — active framework)

`/home/dealsdesk/scripts/mini_pc_tracker.py` is the live framework for finding mini PCs matching Brian's inference-node spec (8845HS/7940HS, 780M, OCuLink, 2x 2.5GbE, USB4, 1TB+ NVMe, free M.2; RAM tiers 16/24/32/64/96/128GB). Contains:
- `SpecParser.parse_title()` — regex-parses vendor titles into normalized `MiniPCSpec`
- `MiniPCSpec.calculate_match_score()` — weights: RAM≥32 (30) + 780M (25) + OCuLink (20) + 2.5GbE (15) + USB4 (10) + free M.2 (10) + 1TB (5) + CPU (5); ≥70 = target match
- `SpecDatabase` — `mini_pc_specs`, `mini_pc_price_history`, `mini_pc_scrape_log` tables
- `BaseScraper` + `MiniPCTracker` orchestrator + per-vendor `SEARCH_QUERIES`
- Vendor scrapers (GMKtec/AOOSTAR/Firebat/Beelink/Newegg/Amazon) routed to SBOS teams via goal #1568 + 6 tasks in `successbrian_os.tasks` (dealsdesk + crewai-analyst)

**Pitfall (Aug 2026):** 8845HS mini PCs use SOLDERED LPDDR5x-7500, not SODIMM. There is no "32GB DDR5 SODIMM" 8845HS unit. Pre-configured is NOT more expensive than barebones+DIY.

## Training Docs

- `builds/dealsdesk-procurement-training.md` — DealsDesk onboarding
- `builds/dealsdesk-system-upgrade-aug2026.md` — Full system upgrade prompt
- `builds/sept-oct-upgrade-plan.md` — Sept/Oct $1,600/month budget allocation
- `builds/content-pipeline-build-plan.md` — Content strategy pipeline architecture

## References

- `references/ddr3-ram-procurement-aug2026.md` — Chinese OEM dual-socket board DDR3 RAM specs, 32GB 8Rx4 RDIMM pricing, RFQ template, Chinese supplier payment methods (2026), sourcing_price_history tracking
- `references/ddr3-ram-procurement-aug2026-session2.md` — Session 2: Huananzhi/Kllisre X79 board reality (4 DIMM slots, 128GB max), 32GB DDR3L-1600 8Rx4 RDIMM specs, RFQ with $60-70 target, retail floor $88-120, Chinese supplier payment methods 2026 (Alipay+, WeChat Pay International, CIPS, USDT TRC20)
- `references/tesla-m40-gpu-procurement-aug2026.md` — Tesla M40 24GB sourcing: market floor $135, avg $190, need 7 cards for 8-node inference cluster, canonical SKUs NVIDIA-TESLA-M40-12GB/24GB in sourcing_price_history, active cooling mod ($40) + EPS cable ($20) per card, eBay snipe vs refurbisher vs pallet tradeoffs
- `references/ecosystem-node-map-aug10-2026.md` — Complete 20-node inventory with assigned workloads
- `references/k12-firebat-pricing-aug11-2026.md` — K12/DDR5/FIREBAT live pricing, scenario calculators, deal grading
- `references/k12-firebat-ddr5-pricing-aug25-2026.md` — Aug 25 snapshot: 64GB floor $550 (mixed-brand; matched $640+), median RISING to $936, 96GB floor $1,250 (+25% in 4d), K12 barebone $379.99 (banner day 12+), MN56 unchanged, 1TB NVMe softened to $75
- `references/k12-firebat-ddr5-pricing-aug21-2026.md` — Aug 21 snapshot: DDR5 floor BROKE UP (+$64 → $634 on 64GB, +$30 → $1,000 on 96GB), RAM buy-now signal, K12/MN56 unchanged
- `references/k12-firebat-ddr5-pricing-aug14-2026.md` — Aug 14 daily-analysis snapshot: new 64GB SODIMM floor, K8 Plus value finding, scenario math, buying windows
- `references/k12-firebat-ddr5-pricing-aug17-2026.md` — Aug 17 daily-analysis snapshot: 64GB SODIMM eBay floor < $600, Amazon retail rising (DDR5 hike), K12/MN56 unchanged, scenario math
- `references/k12-firebat-ddr5-pricing-aug19-2026.md` — Aug 19 snapshot: 64GB floor $570 (2-day plateau), K12 barebone $379.99, Newegg K12 32GB+512GB $689.99 intraday drop
- `references/k12-firebat-ddr5-pricing-aug27-2026.md` — Aug 27 snapshot: 64GB floor back to $639.99 (mixed-brand outlier cleared), avg flat ~$890, 96GB plateaued $1,250 (3d), K12 barebone $379.99 (banner day 14+), MN56 unchanged w/ $567.99 strikethrough compare-at anomaly, 1TB NVMe $79.99
- `references/k12-firebat-ddr5-pricing-aug31-2026.md` — Aug 31 snapshot: K12 barebone $379.99 (banner day 18+), **K8 Plus 8845HS barebone NEW at $399.99 (down from $489.99)**, K11 8945HS jumped to $709.99 (price increase taking effect), MN56 unchanged + compare-at anomaly cleared, 64GB floor $640-650 stable, 96GB plateaued $1,250, eBay sweep hit 429 rate-limit
- `references/k12-firebat-ddr5-pricing-sep16-2026.md` — Sep 16 snapshot: K12 barebone dropped to $359.99 (banner still active 6+ weeks), 64GB DDR5 stable $640-650/$729.99 Newegg, FIREBAT MN56 404 confirmed discontinued, DB price_reference entries 40+ days stale
- `references/daily-procurement-sweep-checklist.md` — Consolidated 8-step operational runbook for running a full daily hardware procurement analysis (all sources, scripts, scenarios, write-backs)
- `references/procurement-live-capture-protocol.md` — Protocol for when DB prices are >30 days stale: GMKtec/FIREBAT/Amazon/eBay live-capture sequence + output format

## Enterprise SATA vs SAS (Gemini Correction, Aug 2026)

Intel S3610/S3710 and Samsung SM863 are **enterprise SATA**, not SAS. They have PLP capacitors and high write endurance — ideal for read-heavy Postgres. True SAS 12Gbps drives: Samsung PM1633a, PM1643. For the DL380 P420i controller, enterprise SATA at 6Gbps is the sweet spot — quieter fans, same reliability, cheaper.

## DL380 Gen10 Listing (Aug 10, 2026 — FLAGGED SCAM Aug 12)

ID 780118 in marketplace_listings: HP DL360 Gen10, 44-core Xeon 6152, 256GB DDR4, 1.92TB SSD + 8x1.2TB SAS — listed ~$426. **DO NOT BUY — flagged as scam Aug 12, 2026.** Seller is `servershopping` (alias `servershopping_com`), a UK outfit (2 joule rd, GB) using dropdown-bait pricing. The "44-core/52-core" headline is a variation option; base price is for a low-end config, and UK shipping + import fees kill the deal. Both aliases are in `seller_blacklist`. As of Aug 12 there were NO legit ready-to-boot 128GB+ servers in the DB — the only two were this scam seller.

## Staging Table + Validation Pipeline (Aug 12, 2026)

**Architecture correction from Brian:** do NOT block/filter at the scraper level. Scrapers insert raw into a STAGING table; a validation pipeline rejects what we don't want and promotes the clean remainder. Single source of truth for filter rules, audit trail, and collection decoupled from curation.

```
Scrapers → marketplace_listings_staging (raw, everything)
         → validate_and_promote_listings.py (cron */15)
              ├─ rejects → listing_rejection_log (rule + reason + timestamp)
              └─ promotes → marketplace_listings (clean)
```

- Staging table: `public.marketplace_listings_staging` (mirrors main + `staging_id`, `received_at`, `processed_at`, `promotion_status`, `rejection_reason`, `source_scraper`)
- Rejection log: `public.listing_rejection_log` (`rejection_rule`, `rejection_reason`, `rejected_at`)
- Validation script: `/home/dealsdesk/scripts/validate_and_promote_listings.py` (system crontab `*/15 * * * *`)
- Daily monitor reads ONLY `marketplace_listings` (already clean). Never read staging for deal decisions.

**Filter rules (Brian's non-negotiables):**
1. RAM < 16GB → reject (including 2x4GB=8GB and 2x8GB=16GB kits). Only 16GB+ sticks are buyable.
2. I/O Shields (any price) → reject. "I am not buying I/O shields."
3. EPS 12V / riser power cables for Dell PowerEdge/Precision → reject (Brian has no Dell PowerEdge servers and won't run GPUs in his DL380s).
4. Seller blacklist (`seller_blacklist` table) → reject on sight.

## eBay Scam Detection & Rate Limiting (Aug 12)

**Dropdown-bait scam pattern:** "52-core Xeon" / "44-core" titles where the headline price is for a low-end config and the real spec is a higher-priced variation. Giveaway: URL contains `var=` and `source_id` is 3-part `v1|{itemId}|{variationId}`. Always resolve the variation before trusting a price.

**European seller red flag:** item location `country = GB` (or other non-US) → high shipping + import duties; the "steal" price is fake once landed cost is factored. Fetch item detail via Browse API `GET /item/v1|{itemId}|{variationId}` to confirm seller username + country BEFORE recommending a buy. Seller aliases can differ (`servershopping` vs `servershopping_com` — same outfit); block both.

**Rate limiting — burst vs sustained:** eBay stops around ~100 API calls in a burst. The 429s are NOT from total volume — they're from firing all calls back-to-back with no spacing. Fix: spread calls (0.5–2s random jitter between each), exponential backoff on 429 (2s→4s→8s), cap per-run. Do NOT attempt "fire 1 minute before auction close" — Hermes cron can't do relative scheduling and it adds no decision time.

## Pitfalls

### Schema & DB

- **SCHEMA: `procurement_targets`, `pricing_history`, `scraper_targets` are in `public` schema, NOT `altair`.** Queries like `SELECT * FROM altair.procurement_targets` WILL fail. Use `public.procurement_targets` or omit schema prefix.
- **`pricing_history` column is `captured_at` NOT `fetched_at`.** `ORDER BY captured_at DESC`, never `fetched_at`. Verified Aug 11.
- **`price_history` (no suffix) is a simpler table** — `id, item_name, price, source, checked_at`. Use for quick spot-checks; `pricing_history` for procurement-linked tracking.
- **`public.builds` and `public.build_items` DO NOT EXIST** (Aug 11). These are referenced in the build-planner skill but were never created. The canonical build tracking is elsewhere — check `inv_inventory` and `procurement_targets` for hardware needs.
- **NULL search_query crashes scraper_targets** — use `COALESCE(pt.search_terms->>0, pt.component_name)` as fallback. Fixed Aug 10.
- **component_pricing is dead** (17 rows, May 2026). Use `procurement_targets`.
- **`sourcing_price_history` (public) — the live eBay BIN sweep output.** Columns: `sku` (UNIQUE, upserted), `product_type`, `form_factor`, `capacity_gb`, `speed_mhz`, `min_price`, `avg_price`, `last_checked`, `source_url`, `confidence_score`. There is NO `item_name` and NO `captured_at` — query by `sku`/`product_type`, order by `last_checked`. Written by `ddr5_nvme_price_sweep.py --store`.
- **`price_snapshot_log` (public) — same sweep, dated snapshot.** Columns: `sku`, `component_name`, `category`, `min_price`, `avg_price`, `volume_listed`, `source`, `snapshot_date`, `snapshot_ts`. The sweep writes both tables each run; use this one for day-over-day floor trends.
- **`mini_pc_price_history` (public) — `price_usd` + `recorded_at`, NOT `captured_at`.** FK `spec_id` → `mini_pc_specs(id)`. Columns: `spec_id, price_usd, in_stock, vendor_url, source, recorded_at`.
- **`mini_pc_specs` is essentially EMPTY (1 row: AOOSTAR G-FD7).** K12 / FIREBAT MN56 are NOT tracked in the DB — no rows carry their `cpu_model`/`ram_gb`. K12/MN56 current pricing must be browser-captured live from gmktec.com / firebatpc.com / newegg.com each run; do not expect it in a table.
- **PostgreSQL local auth uses `successbrian`, not `altair`.** `psql -U altair` on localhost fails with `Peer authentication failed`. Use `psql -U successbrian -d ecosystem_central` for all local procurement queries.

### Web Search & Pricing Discovery (Aug 11)

- **web_search is USELESS for hardware pricing.** SearXNG returns generic brand pages (amazon.com storefronts, Wikipedia, manufacturer homepages) with ZERO pricing data. Do NOT rely on web_search for price discovery.
- **eBay blocks browser automation.** `browser_navigate` to ebay.com returns error pages. For eBay pricing, use DealsDesk scrapers or manual check. Do not attempt browser to ebay.com.
- **web_extract does NOT work with SearXNG backend.** The error is explicit: "SearXNG is a search-only backend and cannot extract URL content." Configure `web.extract_backend` to firecrawl, tavily, exa, or parallel.
- **Pricing workflow that works:** browser to manufacturer sites (gmktec.com, firebatpc.com) for MSRP → browser to amazon.com for retail → use DB price_history for trend tracking. This is the ONLY reliable path right now.
- **Newegg splits prices across multiple lines in the accessibility tree.** `StaticText "$"` appears on one line, dollar-amount digits on the next, and cents on a third. Direct regex on the full snapshot string will miss most prices. Use terminal grep on the saved snapshot file, or reconstruct prices from consecutive `StaticText` lines containing only digits/decimal points.
- **GMKtec Shopify variant labels can show "Variant sold out or unavailable" while Add to Cart is actually enabled.** The label text is a theme display bug; the checkout button state is the source of truth. Always check `button[disabled]` / `Add To Cart` enabled state rather than the radio label text when verifying barebone availability.
- **GMKtec direct product URLs may return 404.** Verified Sep 16, 2026: `/products/gmktec-k12-mini-pc-amd-ryzen-7-8745hs` returned 404 despite the product existing and being on sale. Fallback: navigate to `/collections/mini-pc` or `/collections/all` and click through to the product page. Always verify the product page loads and shows the price before recording it.
- **Firebat product line pages may return 404 when discontinued.** Verified Sep 16, 2026: `/collections/mn56` on firebatpc.com returned 404, confirming MN56 is off-market. Cross-check via search or Amazon/eBay to distinguish "temporarily out of stock" from "permanently discontinued" before removing from planning.

### Product Reality Checks (Aug 11)

- **GMKtec K12 barebone NOW EXISTS (verified Aug 19, 2026).** Prior "no barebone" note was wrong/stale. Three K12 configs on gmktec.com: **Barebone (No DDR & SSD & OS) $379.99** (reg $559.99, SKU K12-7-00S), 32GB+1TB $809.99, 64GB+1TB $1,149.99. K12 has dual DDR5-5600 SODIMM slots (MAX 128GB) — NOT soldered LPDDR5x. BUY 2 = $15 off ($744.98/pair). Newegg carries K12 32GB+512GB @ $719.99.
- **FIREBAT MN56 availability (updated Sep 7, 2026):** 8745HS variant is **SOLD OUT** at $876.82. H 255 variant is the only in-stock option at **$988.00** (sale from $1,185.00). No barebone config exists for either variant. The H 255 price jumped +$160 in 4 days ($827.81→$988.00). If you want an MN56, buy during the next sale cycle or wait for 8745HS restock.
- **Single 64GB DDR5 SODIMM sticks essentially don't exist** in the consumer market. All 64GB DDR5 is 2×32GB kits at $730-$1,000. Budget accordingly.
- **128GB DDR5 SODIMM (2×64GB) does not exist at all** (Aug 14). Since single 64GB sticks don't exist, no 2×64GB kit exists either. Ceiling for a SODIMM node today is 2×48GB (96GB) at ~$1,515 (eBay BIN median). Drop 128GB SODIMM from any planning — it's vaporware, not a "wait for it" item. **Sep 7 update:** Newegg Crucial 128GB kit exists at $2,215.99 but is a specialty SKU with virtually no market. Still not a viable build component.
- **GMKtec K8 Plus (8845HS) @ $399.99 is the cheapest 8845HS-class machine** (Sep 7, 2026) — $20 more than K12 H255 ($379.99) for the better 8845HS CPU + NPU. Verify OCuLink before switching targets from K12.
- **64GB SODIMM floor trend (Sep 7, 2026):** Newegg retail floor $729.99 (PNY DDR5-5600). eBay matched-brand floor $640-650 stable. eBay SOLD avg $963.52 (28 samples) confirms real transaction prices are ~$900-960. **Permanently kill any $150-200 target.** Budget $650-730 per kit depending on source.
- **K12 price-increase banner pattern (Sep 7, 2026):** Banner has been live for 22+ days. K11's +39% jump executed Aug 27→Sep 1. Historical pattern suggests K12 increase executes within 2-3 weeks of banner appearance. **K12 @ $379.99 is on borrowed time.**
- **Permanently dead targets (Sep 7, 2026):** "$250 K12 barebone" and "$550 FIREBAT MN56" are no longer realistic. Remove from all planning documents and scenario models.

### Running a Full Daily Procurement Sweep

The individual skills cover their slices (hardware-market-sweep for pricing, hardware-price-breakpoints for tier analysis, mini_pc_tracker for mini PCs) but no single skill provides the **consolidated sequence** for a complete daily procurement analysis. Use `references/daily-procurement-sweep-checklist.md` — an 8-step operational runbook covering all sources, scripts, scenario calculations, and SBOS write-backs. Key gotchas:

- **price_check.py fails from cron** — K11-Alpha DB auth (100.118.53.47) not in cron env. Use local PG connection as fallback.
- **Amazon is unreliable in cron** — no residential proxy = bot-detection pages. Fallback: manufacturer sites + DB.
- **Mini PC DB entries are 40+ days stale** — `price_reference` for K12/DDR5/MN56 last updated Aug 8. Must browser-capture live from gmktec.com/firebatpc.com/newegg.com each run. **Live-capture validation protocol (Sep 19):** When `price_reference`/`mini_pc_price_history` for K12/MN56/FIREBAT is >30 days stale, NEVER use DB values as authoritative for current pricing. Sequence: (1) Browser-capture GMKtec `/collections/mini-pc` for K12/K8 Plus MSRP + banner status, (2) Browser-capture FIREBAT `/collections/all` for stock status + price, (3) Browser Amazon search for retail, (4) eBay sidebar price distribution for market depth, (5) THEN cross-reference with DB as floor/trend only. Live captures are the source of truth for these items. See `references/procurement-live-capture-protocol.md`.
- **Always verify what "today's price" actually means** — some reference doc prices are days or weeks old. Note the date alongside any price you quote.

### Hardware & Infrastructure

- **Enterprise SATA vs SAS confusion** — Intel S3610/S3710 and Samsung SM863 are enterprise SATA (not SAS).
- **K11 hardware specs must be verified** — Radeon 780M integrated, NOT discrete GPUs.
- **128GB M.2 SATA drives in inventory** (IDs 50-64, 11 available). Check existing inventory before sourcing new SSDs.

### SBOS Task/Goal System

- **worker_type must exist in delegation_worker_types** before creating tasks.
- **goals table has no target_date column** — use tasks.due_date.
- **tasks link via entity_type/entity_id** not goal_id FK.
- **Sync is idempotent** — safe to re-run. Clean duplicates with GROUP BY.
