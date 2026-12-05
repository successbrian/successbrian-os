---
name: marketplace-listing-monitor
description: "Daily re-check of eBay/CL listings for price/status changes."
version: 1.0.0
author: Altair
tags: [dealsdesk, monitoring, ebay, craigslist, marketplace, intelligence]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Marketplace Listing Activity Monitor

## Purpose
Continuous verification that tracked listings are still active and haven't changed (price, condition, best_offer, ended/removed). Feeds intelligence into deal_pipeline, procurement, and acquisition decisions.

## Trigger
Use when: building or operating the daily listing re-check system, integrating with deal_pipeline for active deal monitoring, or adding new marketplace sources to the monitoring loop.

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│              LISTING ACTIVITY MONITOR (daily 6am)               │
├─────────────────────────────────────────────────────────────────┤
│  PRIORITY TIERS (what gets re-checked)                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐              │
│  │ TIER 1      │  │ TIER 2      │  │ TIER 3      │              │
│  │ deal_pipeline│  │ Top discounts│  │ All active  │              │
│  │ active deals │  │ (Steal/Insane)│  │ marketplace_│              │
│  │ ~20 items    │  │ ~50 items   │  │ listings    │              │
│  │ CRITICAL     │  │ HIGH        │  │ ~1000 items │              │
│  └─────────────┘  └─────────────┘  └─────────────┘              │
├─────────────────────────────────────────────────────────────────┤
│  CHECK TYPES PER PLATFORM                                        │
│  ┌────────────────────┬──────────────────────────────────────┐  │
│  │ eBay               │ Browse API item_summary/search by    │  │
│  │                    │ itemId → price, condition, status,   │  │
│  │                    │ best_offer, ending_soon, seller      │  │
│  ├────────────────────┼──────────────────────────────────────┤  │
│  │ Craigslist         │ HTTP GET listing URL → parse HTML    │  │
│  │                    │ for price, status flags (removed,    │  │
│  │                    │ expired, flagged), best_offer eqiv   │  │
│  └────────────────────┴──────────────────────────────────────┘  │
├─────────────────────────────────────────────────────────────────┤
│  OUTPUTS                                                         │
│  1. marketplace_listings: UPDATE last_seen, price, status       │
│  2. deal_pipeline: UPDATE acquisition_cost, status if changed   │
│  3. listing_activity_log: INSERT (audit trail)                  │
│  4. Daily Telegram report: price drops, ended, new best offers  │
└─────────────────────────────────────────────────────────────────┘
```

## Core Tables (ecosystem_central)

| Table | Purpose | Key Columns |
|-------|---------|-------------|
| `marketplace_listings` | Source of truth for all scraped listings | id, source, source_id, title, price, status, last_seen, deal_tier, discount_pct |
| `deal_pipeline` | Active acquisition targets | deal_id, external_listing_id, status, tier, acquisition_cost |
| `listing_activity_log` | Audit trail of every re-check | id, source, source_id, check_at, old_price, new_price, old_status, new_status, change_summary, raw_response |

**Critical:** `marketplace_listings.source_id` for eBay uses format `v1|{itemId}|{variation}`. Extract itemId for Browse API `GET /item/{itemId}`.

## Implementation Components

### 1. Core Monitor Module
`/home/dealsdesk/listing_activity_monitor.py` — Class-based, configurable tiers, pluggable platform checkers.

### 2. eBay Rechecker
Uses existing `ebay_client.py` OAuth + `ebay_client.get_access_token()`.
Endpoint: `GET https://api.ebay.com/buy/browse/v1/item/{itemId}`
Returns: `price`, `condition`, `itemEndDate`, `buyingOptions` (BEST_OFFER), `seller`.

### 3. Craigslist Rechecker
Reuses `craigslist_scraper.py` parse logic.
Direct GET to listing URL → parse for:
- Price change (`.price` element)
- Status flags: "deleted", "flagged for removal", "expired"
- Rate limit: 1 req/sec with delays

### 4. Tier Selection Queries
```sql
-- TIER 1: deal_pipeline active deals
SELECT ml.source, ml.source_id, ml.title, ml.price, dp.deal_id, dp.status as deal_status
FROM marketplace_listings ml
JOIN deal_pipeline dp ON dp.external_listing_id = ml.source_id
WHERE dp.status IN ('DISCOVERED','GRADED','APPROVED','ACQUIRED','LISTED')
  AND ml.status = 'active';

-- TIER 2: Top discounts (Steal/Insane)
SELECT source, source_id, title, price, discount_pct, deal_tier
FROM marketplace_listings
WHERE status = 'active' AND deal_tier IN ('Steal','Insane') AND discount_pct >= 50;

-- TIER 3: All active (sampled)
SELECT source, source_id, title, price FROM marketplace_listings WHERE status = 'active';
```

### 5. listing_activity_log Table
```sql
CREATE TABLE listing_activity_log (
    id BIGSERIAL PRIMARY KEY,
    source TEXT NOT NULL,
    source_id TEXT NOT NULL,
    check_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    old_price NUMERIC(10,2),
    new_price NUMERIC(10,2),
    old_status TEXT,
    new_status TEXT,
    change_summary TEXT,  -- LIVE column is change_summary (NOT change_type). Observed: 'status: active -> ended', 'status: active -> removed', 'no changes', 'recheck error: bad_source_id'
    raw_response JSONB
);
CREATE INDEX idx_listing_activity_source ON listing_activity_log(source, source_id);
CREATE INDEX idx_listing_activity_check_at ON listing_activity_log(check_at);
```

## Change Detection Rules

| Change Type | Detection | Action |
|-------------|-----------|--------|
| Price drop | new_price < old_price * 0.95 | UPDATE marketplace_listings.price, alert if Tier 1/2 |
| Price increase | new_price > old_price * 1.05 | UPDATE marketplace_listings.price |
| Ended (eBay) | itemEndDate < NOW() | SET status='ended', alert |
| Removed (CL) | HTML contains "deleted"/"flagged"/"expired" | SET status='removed', alert |
| Best Offer gained | BEST_OFFER in buyingOptions (wasn't before) | Flag for negotiation |
| Best Offer lost | BEST_OFFER removed | Note in log |
| Condition change | condition field differs | UPDATE, log |

## Daily Intelligence Report (Telegram)

```
📊 LISTING ACTIVITY REPORT — 2026-08-13 06:00 CDT

🎯 TIER 1 — Deal Pipeline (20 checked)
   ✅ 18 unchanged
   💰 2 price drops: Dell OptiPlex 7050 $49.99→$42.50, X99 Board $35→$28
   ⚰️ 0 ended

💎 TIER 2 — Steal/Insane Discounts (47 checked)
   ✅ 42 unchanged  
   💰 3 price drops
   💬 2 new Best Offer enabled
   ⚰️ 2 ended/removed

📦 TIER 3 — All Active eBay (950) / CL (58) — sampled 100
   💰 12 price changes
   ⚰️ 8 ended

📈 NET: +5 actionable price drops for acquisition review
```

## Deployment

- **Cron**: `30 4 * * *` (daily 4:30am CDT) — avoids 6am schedule congestion (master_health_check, daily_report, MLM scout); fresh eBay API quota (resets midnight UTC = 7pm CDT)
- **Wrapper**: `/home/dealsdesk/listing_activity_monitor.py` — no_agent=True cron job (job_id: listing_activity_monitor_430, created via cronjob action=create)
- **Delivery**: Telegram to Brian's chat_id (origin delivery)
- **Mode**: `no_agent=True` with script wrapper for reliability; idempotent — safe every morning
- **Schedule rationale**: 4:30am = fresh eBay API quota (resets midnight UTC = 7pm CDT), system quiet, before Brian's Crew 2 at 7:30am and Idemia at 5:30pm

**Tier timing split:**
  - Tier 1 (deal_pipeline ~20 items): 4:30am daily, CRITICAL — checked first
  - Tier 2 (Steal/Insane discounts ~50 items): within same 4:30am window after Tier 1
  - Tier 3 (sample ~100 active): separate lighter run; can run at 2pm if system load is high

## Integration Points

- **procurement-pipeline**: Feeds price changes back to `pricing_history` and `procurement_targets.current_market`
- **deal_pipeline**: Updates `acquisition_cost` and `status` when source listing changes
- **dealsdesk_agent.py**: Reuses Telegram alerting, eBay auth, DB connection patterns
- **ebay_price_monitor.py**: Reuses price ceiling logic, Browse API patterns

## References

- `references/listing-monitor-architecture.md` — Full architecture from Aug 12 2026 design session
- `references/ebay-browse-api-item-detail.md` — Item detail endpoint usage notes
- `references/craigslist-recheck-patterns.md` — HTML parsing patterns for status detection
- `references/dropdown-scam-detection.md` — Multi-variation dropdown bait detection (source_id format + title patterns + validation pipeline)
- `references/picclick-seller-guard.md` — PicClick is an eBay mirror: shared seller blacklist, detail-page `#seller` markup, the 403→`lasturl` cookie requirement, and the title-only vs `v1|variant` detection-parity trap (PicClick has no variation flag, so loose title detection false-positives on legit single-config listings).
- `references/picclick-component-server-scraper.md` — PicClick component + Gen8/9/10 server sourcing: classification ordering (part→server→storage→ram/gpu/cpu), the `dl380[p]?` regex gotcha, HP/Dell generation→RAM-type mapping, `itemprop="price"` extraction, and manual dedup (`marketplace_listings` has no `url`/`source_id` unique constraint).

## Pitfalls

1. **eBay source_id parsing**: Format is `v1|{itemId}|{variation}` — must extract itemId for `/item/{itemId}` call. Variation suffix may be `0` (no variation) or variation ID.

2. **Craigslist rate limiting**: No API — strict 1 req/sec. Batch with `time.sleep(1)` between requests. Use session reuse.

3. **Tier 3 sampling**: Don't re-check all 1000+ active listings daily. Sample 100-200 random active listings per run; rotate coverage over 5-7 days.

4. **deal_pipeline join key**: `deal_pipeline.external_listing_id` = `marketplace_listings.source_id`. Verified working Aug 12.

5. **Status values**: `marketplace_listings.status` uses: 'active', 'ended', 'deleted', 'dropped', 'dropped_low_value', 'excluded', 'dead', 'scam', 'home_base', 'acquired'. Monitor only 'active' listings.

6. **Telegram token**: Reuse `TELEGRAM_BOT_TOKEN` from `dealsdesk_agent.py` env loading pattern (checks `~/.hermes/.env` and `/home/successbrian/.hermes/.env`).

7. **DB user**: Use `memory_writer` / `Mem0ry_Wr1t3!2026` (same as `ebay_price_monitor.py`) for writes. `postgres` superuser for DDL.

8. **`excluded_reason` set but `status='active'` bug**: Some scrapers (ebay_typo_sniper) write `excluded_reason` (e.g. "I/O shield/backplate/bracket mispriced...", "P designation (not dual compatible)") but leave `status='active'`, so rejected junk still shows as live deals. Detect: `SELECT id FROM marketplace_listings WHERE status='active' AND excluded_reason IS NOT NULL;`. Fix: `UPDATE marketplace_listings SET status='excluded' WHERE status='active' AND excluded_reason IS NOT NULL;` (18 rows fixed 2026-08-13). Also watch for active rows with `discount_pct < 10` that are NOT 'dropped' — Rule #1 violation (1 misgraded 'Steal' Ryzen PC at 8.67% found & dropped same day).

9. **`deal_tier` has NO normalization layer** — 24 distinct values from ≥6 grading schemes writing to the same column: S/A/B/C (`scripts/deal_hunter.py`, `scripts/flip_pipeline.py`), STEAL/GREAT/GOOD/FAIR/WATCH/SKIP (`scripts/jawa_full_sweep.py`), Insane/Steal/Good (`dealsdesk_agent.py` `budget_aware_tier`: Insane≥80 / Steal≥50 / else Good), numeric 5/4/3/2 (dead `run_typo_sniper_fast.py`), SNATCH/HOT/WARM (dead `typo_sniper_run.py`), plus REJECTED_OBSOLETE/REJECTED_PRICE/DROPPED/None. **Never assume a listing's `deal_tier` matches its `discount_pct`.** Filter by `discount_pct >= 50` (or the numeric threshold) rather than tier names when scanning for Steal/Insane-grade deals. Needs a central enum + normalization step before "tiers are THE feature" can be trusted.

10. **`recheck_craigslist_listing()` omits the `price` key on removed/error paths** — the HTTP-404 (`HTTP {code}`) and `removed_flag` returns are `{"status": "removed", "error": ...}` with NO `price` key, and `{"status": "error", ...}` has none either. The Craigslist loop MUST use `result.get("price") or 0` (not `result["price"]`), otherwise the first removed/404 CL listing raises `KeyError: 'price'` and the run dies mid-Craigslist-loop after eBay already committed. Fixed 2026-08-19; line ~532. The eBay branch (line ~480) was already safe with `.get()` — keep the two branches consistent.

11. **jawa.gg `category_fallback` market values are placeholders, not real comps** — jawa.gg rows graded by `category_fallback` carry a flat market value per category ($1,380 for every gaming PC, $3,300 for RTX 5080, $900 for RTX 4060). Their 54–72% "Insane" `discount_pct` is illusory — the "comp" is a category stub, not an eBay median. Detect with `deal_flags->>'graded_by' = 'category_fallback'` and do NOT trust `discount_pct` / `market_value` on those rows until real comps are backfilled. Also note `deal_score` is a MIXED text column (numeric strings + 'fair'/'good'/'bad'/'exceptional'/'p2' + NULL) — never filter numerically; compute Buy Score = `(market_value / price) * 100` yourself when market_value is a genuine comp.

12. **`rank_infra.py` condition detection missed broken/dead hardware — a "Not Working" Tesla T4 was ranked 83/BUY.** `_extract_condition()` only recognized `new/open_box/refurbished/used` and returned `None` for titles containing "not working"/"for parts"/"as-is", so dead cards scored full risk (10) and completeness, landing BUY. Fixed 2026-08-21: added a `broken` condition (matched FIRST, before `used`/`pull` which would otherwise swallow "not working" as used) + hard gate in `_passes_gates()` (broken → SKIP, score 0) + `broken: -10` risk penalty in `weights.yaml`. If a listing is titled "...Not Working" or "...For Parts" and still shows BUY, re-check `_extract_condition` ordering — the broken patterns must be evaluated before any `used`/`pull` substring match.

13. **jawa.gg `deal_desk_4hr` market values are ~100x inflated (decimal shift) — a SECOND fake-comp bug, distinct from `category_fallback`.** Rows graded by `deal_flags->>'graded_by' = 'deal_desk_4hr'` carry market_value like $38,398.80 for an RTX 4060 (real ~$384), $12,000 for a GTX 1650, $10,282 for a ThinkCentre M92p — producing fake Buy Scores of 13,000–16,000%. Detect with `deal_flags->>'graded_by' = 'deal_desk_4hr'` OR a sanity check `(market_value / price) > 10`. Do NOT trust `market_value` / `discount_pct` / computed Buy Score on these rows until decimal handling is fixed. 59 active jawa.gg rows affected (verified Aug 20 2026). When scanning for "Buy Score > 200%" or any market_value-derived deal, always exclude `source='jawa.gg'` AND cap `market_value` (e.g. `< 2000`) — otherwise the decimal-shift rows drown out every genuine deal.

14. **jawa.gg `deal_desk_4hr` ALSO has the INVERSE bug — market values ~10-50x too LOW, producing NEGATIVE `discount_pct` that clamps at the -999.99/-1000 sentinel.** Distinct from #11 (flat placeholders) and #13 (100x too high). These rows carry a `market_value` that is a tiny fraction of `price` — e.g. a "Ryzen 7 9800X3D / RTX 5090 32GB" build priced $6,249 with `market_value=$450`, a Dell Precision 5690 at $3,299 valued at $250. `discount_pct` saturates at -999.99/-1000 as a sentinel. On Aug 27 2026: 34 active rows at `discount_pct <= -999`, 341 active rows at `discount_pct < 0` (295 jawa.gg REJECTED + 40 ebay REJECTED + small tail). Detect: `SELECT id, source, title, price, market_value, discount_pct FROM marketplace_listings WHERE status='active' AND discount_pct < 0;` (sentinel subset: `discount_pct <= -999`). A prior remediation left a backup artifact `marketplace_listings_fake_mv125_backup_20260819` — do NOT read that as a source. Never trust `market_value`/`discount_pct` on jawa.gg rows without a sanity gate `market_value BETWEEN price*0.05 AND price*20`.

15. **Ghost listings — `deal_tier` IN ('REJECTED','DROPPED') but `status='active'`.** The grading engine writes REJECTED/DROPPED into `deal_tier` but never flips `status` out of 'active', so rejected/dropped junk still shows as live deals and inflates the active count ~40%. Extends pitfall #8 (which covered `excluded_reason`-set-but-active) to the tier column. Detect: `SELECT COUNT(*) FROM marketplace_listings WHERE status='active' AND deal_tier IN ('REJECTED','DROPPED');` — 898 rows Aug 27 2026 (407 REJECTED + 282 DROPPED + ~209 excluded/dropped_low). Fix: flip those rows to their tier-implied status (dropped/dead/excluded), do NOT leave them active. Related-but-separate: the A/B/C/D/S letter-grade leak (#9) has SPREAD from jawa.gg to `ebay` (A/B/C/S) and `n8n` (D) as of Aug 27 2026 — and 13 "C"-tier rows carry `discount_pct >= 50` (genuine deep deals hidden by wrong labels, e.g. i5-6500 @ $11 vs $75 = 85% off). Letter grades are NOT all junk: re-grade on `discount_pct`, don't blanket-delete. Full one-shot audit: `scripts/audit_marketplace_listings_quality.sql`.

16. **`listing_activity_log` LIVE schema differs from the DDL block above** — the real table's audit column is `change_summary` (NOT `change_type`), there is NO `created_at` column (only `check_at`), `id` is `integer` (auto-increment via `listing_activity_log_id_seq`, not BIGSERIAL), and the `idx_listing_activity_source` / `idx_listing_activity_check_at` secondary indexes were never created (only the pkey exists). Queries written from the old `change_type` name will ERROR. Always query `change_summary` + `check_at`.

17. **A suspiciously large "ended (404)" batch in one run is GENUINE, not a token failure.** An expired/invalid eBay token returns 401/403, which the script surfaces as `recheck error: HTTP 401` and counts in the `errors` stat — a true 404 means the item no longer exists. To confirm a big ended-count is real: (a) the run's `errors` count should be tiny (only `bad_source_id` rows), and (b) compare the `change_summary` distribution against the prior day — a step-change (e.g. 9 ended → 73 ended) signals a seller's ~30-day listing batch expiring in unison (e.g. 43 Tesla M40 + 23 RTX A2000 all ended the same morning). This is normal churn, not a bug — the monitor correctly flips those `active` → `ended` and cleans the active deal pool.

18. **PicClick is an eBay mirror — use the SAME `seller_blacklist`, never a separate PicClick list.** The seller on a PicClick detail page (`<a id="seller" href="/seller/{username}">`) is the same eBay username. A seller blocked on eBay must be blocked on PicClick too; the shared `public.seller_blacklist` (unique on `seller`, idempotent `ON CONFLICT (seller) DO UPDATE`) is the single source of truth. Two further gotchas, detailed in `references/picclick-seller-guard.md`: (a) PicClick detail pages 403 unless the request carries the `lasturl` cookie set by the search page — use a cookie-jar opener + Referer, a bare curl/urlopen 403s; (b) PicClick exposes only a plain numeric item id (no `v1|variant` flag), so the eBay hunt's title detection (`is_multi_config` / `PREMIUM_PART`) false-positives if applied title-only — restrict PicClick title detection to 3+ capacities / 2+ "E5-xxxx" models / slash-separated config lists. The subtle premium-part-at-cheap-variant scam stays in the eBay daily hunt; its sellers land in the shared blacklist and are then auto-blocked on PicClick.