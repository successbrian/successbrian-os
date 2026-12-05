# Deal Desk Grading Engine

Location: `/home/dealsdesk/grading_engine.py`
Database: `ecosystem_central.marketplace_listings` (user: `memory_writer`)

## ⚠️ CURRENT STATE (2026-08-14) — READ THIS FIRST

The tier + graded_by scheme below is **STALE**. A 2026-08-08 migration ("letter-grade tiers A/S/B/C/GREAT → standard tiers") changed the live data. As of 2026-08-14:

**Live `deal_tier` values** (active listings): `S` (11, avg $805 profit), `SNATCH` (11, avg $250), `Steal` (1), `A` (140), `B` (59), `C` (81), `Dropped` (144 — mixed/ambiguous), `Good Deal` (5). Legacy `Insane` = **0 active**.

**Live `deal_flags->>'graded_by'` values**: `deal_desk_4hr` (1185), `deal_desk_4hr_regrade` (228), `category_fallback` (171), `dealsdesk_5am_batch` (39), NULL (68). Legacy `pattern_match` = **0 active**.

**Consequence (fixed 2026-08-14):** `daily_flips.py` filtered on `deal_tier IN ('Insane','Steal')` AND `graded_by = 'pattern_match'` — which matched ~0 rows after the migration, so Meghan's #1 revenue stream (Deal flipping) showed "No flips found today". Fixed to `deal_tier IN ('S','SNATCH','Steal','Insane')` + exclude `category_fallback`. Now surfaces 11 flips / ~$7,265 profit. **If daily_flips returns 0, check the tier/graded_by scheme first — it has drifted before and will again.**

**VACUUM ANALYZE blocker (root-caused 2026-08-14):** `VACUUM ANALYZE people.people` (206M rows) is NOT failing from peer-auth — an automated "IO starver" guard runs `pg_terminate_backend` against any `query ILIKE '%VACUUM%'` (plus `people.p` claim scans and >5min queries) to protect the enrichment pipeline. Postgres log ~04:36:52 shows: `EXPLAIN -- Pre-kill: VACUUM (IO starver), alias 'people.p' claim scans, and long-running (>5min) queries SELECT count(pid) FROM pg_stat_activity WHERE false AND (...)`. Same guard killed `DELETE FROM people.emails WHERE email LIKE '[%'` (08-13 04:38) and `COUNT(*) FROM people.people` (08-13 08:32). See dev task #157.

## Purpose

Grades Craigslist listings by comparing listing price to real market value (eBay sold comps). Assigns `deal_tier` (Insane/Steal/Excellent Deal/Good Deal/Marginal/Non-Tech), `market_value`, `discount_pct`, and `deal_flags`.

## Fixes Applied (2026-07-05)

### Bug: `description` column doesn't exist
The table has `body_text`, not `description`. The original query `SELECT id, title, description, price...` failed with `UndefinedColumn`. Fixed to use `body_text`.

### Bug: Tier name case mismatch
The grading engine returned lowercase tier names (`insane`, `steal`, `excellent`, `deal`, `marginal`) but the DB had mixed case (`Insane`, `Steal`, `Excellent Deal`, `F`, `C`, etc.). Standardized to title case:

| Discount | Tier |
|----------|------|
| ≥40% | Insane |
| ≥25% | Steal |
| ≥20% | Excellent Deal |
| ≥10% | Good Deal |
| ≥0% | Marginal |
| <0% | Non-Tech |

### Feature: Category-fallback capping
The `estimate_by_category()` function multiplies listing price by a category multiplier (1.2-1.4x) to estimate market value. This was producing false Insane/Steal tiers for items without real comps. Fix: category-fallback items are capped at "Good Deal" max. Only pattern-matched items (matched against `MARKET_VALUES` list) can get Insane/Steal.

### Feature: deal_flags tagging
Each graded listing now carries `deal_flags` JSONB indicating the grading method:
- `{"graded_by": "pattern_match"}` — matched a known product pattern
- `{"graded_by": "category_fallback"}` — used category multiplier

This lets downstream queries filter to only real comps.

## Market Value Patterns

The grading engine has ~40 product patterns covering:
- Dell Optiplex (7060, 7050, 9020, 3050, 7010)
- HP ProDesk/EliteDesk (600 G1-G5)
- HP Z-series workstations
- Lenovo ThinkCentre (M910, M700-M900, M82-M93)
- Lenovo ThinkStation (P3/P5)
- MacBook Pro (13/14/16, M1-M3 + Intel)
- MacBook Air (M1/M2 + Intel)
- iMac (27 5K, 21.5)
- Mac Mini/Mac Pro
- Dell PowerEdge (R730, R740, R710/R720)
- HP ProLiant (DL Gen8-10)
- Supermicro servers
- ThinkPad (X1 Carbon, T480/T490, P50-P53)
- Dell Latitude (54xx, 53xx, E-series)
- Monitors (generic, UltraSharp, large format)
- GPUs (RTX 20/30/40, GTX 1050-1080, GTX 1650-1660, Radeon RX)
- Dell All-in-One
- Ubiquiti/Cisco/MikroTik networking gear

### Fix: Mac Mini/Mac Pro year-based valuation (2026-07-05)

The single pattern `mac (?:mini|pro)` assigned $900 market value to ALL Mac Minis/Pros regardless of year. Split into year-aware patterns:

```python
# Mac Mini (post-2018 only — older ones are worth much less)
(r'mac\s+mini.*(?:m[1-4]|201[89]|202[0-9])', 'Mac Mini M1-M4 or 2018+', 350, 900),
(r'mac\s+mini', 'Mac Mini (older)', 50, 150),
# Mac Pro (2013+ trashcan or 2019+ cheese grater)
(r'mac\s+pro.*(?:201[3-9]|202[0-9]|cylinder|trashcan)', 'Mac Pro 2013+', 400, 2000),
(r'mac\s+pro', 'Mac Pro (older)', 100, 300),
```

This eliminated 21 old Mac Minis and 34 old Mac Pros that were falsely valued at $900. Older models now correctly fall to Non-Tech or Marginal tiers.

### Filter: Empty box exclusion

Added `title !~* 'box only|empty box|box for'` to the daily flips query to exclude 4 listings that were empty boxes priced at $20 but matched hardware patterns.

## Processing

The engine processes in batches of 10,000 (configurable via LIMIT). Run manually:
```bash
cd /home/dealsdesk && python3 grading_engine.py
```

Currently 33,583 listings graded. The `dealdesk-4hour-cycle` and `dealdesk-daily-sweep` cron jobs run under the `dealdesk` profile but don't currently invoke the grading engine — they do inventory summaries and A2A reporting.
