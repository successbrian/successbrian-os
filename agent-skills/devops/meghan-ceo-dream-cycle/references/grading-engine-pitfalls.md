# Grading Engine Pitfalls Discovered 2026-07-05

## Exclusion Pattern Mechanism

Non-hardware listings (adapters, chargers, power supplies, empty boxes, "looking to buy") match hardware patterns like `mac mini`. 

**Fix applied:**
1. Add EXCLUSION pattern FIRST in MARKET_VALUES list:
   ```python
   (r'(?:adapter|charger|power\s*supply|empty\s*box|box\s*only|looking\s*to\s*buy).*', 'Non-hardware (excluded)', 0, 0),
   ```
2. Update `find_market_value()` to return None when mv == 0:
   ```python
   if mv == 0:  # Exclusion pattern — force to non-tech
       return None, "EXCLUDED: " + desc, 0, 0
   ```
3. Items with mv=0 go to category-fallback and get marked Non-Tech

## Mac Year-Based Depreciation

Old single pattern `mac (?:mini|pro)` assigned $300-1500 to ALL Macs regardless of year.

**Fix applied:** Split into year/model-specific patterns:
- Mac Mini M1-M4 or 2018+ → $350-900
- Mac Mini older → $50-150
- Mac Pro 2013+ (trashcan/cylinder) → $400-2000
- Mac Pro older (cheese grater pre-2013) → $100-300

## Category-Fallback Capping

`estimate_by_category()` multiplies price by 1.2-1.4x, making everything look like a deal.

**Fix applied:** Category-fallback items capped at "Good Deal" max:
```python
if raw_tier in ('Insane', 'Steal'):
    tier = 'Good Deal'
```
Only pattern-matched items can get Insane/Steal. Both methods record grading method in `deal_flags` JSONB:
- Pattern match: `{"graded_by": "pattern_match"}`
- Category fallback: `{"graded_by": "category_fallback"}`

## Tier Naming Standardization

Grading engine used lowercase ('insane', 'steal') but DB used Proper Case ('Insane', 'Steal').

**Fix applied:** Standardized `compute_tier()` to return: 'Insane', 'Steal', 'Excellent Deal', 'Good Deal', 'Marginal', 'Non-Tech'.

## Column Name Bug

SQL referenced `description` column but table uses `body_text`.

**Fix applied:** Changed to `body_text` in SELECT query.

## Tier Name Migration Gap (Discovered 2026-08-08)

174 pattern_matched listings retained legacy letter-grade tier names (A, S, B, C, GREAT) after the July 5 standardization to Insane/Steal/Excellent Deal/Good Deal/Marginal/Non-Tech. The grading engine's July 5 fix only applied to NEW gradings — existing pattern_matched rows were never backfilled.

This caused `daily_flips.py` to return zero results because its query required both `deal_tier IN ('Insane', 'Steal')` AND `deal_flags->>'graded_by' = 'pattern_match'`. The 174 pattern_matched listings had letter-grade tiers, so the IN clause excluded them all.

**Fix applied (2026-08-08):** Backfilled all pattern_matched listings using their existing `discount_pct` values:
```sql
UPDATE marketplace_listings 
SET deal_tier = CASE 
    WHEN discount_pct >= 40 THEN 'Insane'
    WHEN discount_pct >= 25 THEN 'Steal'
    WHEN discount_pct >= 20 THEN 'Excellent Deal'
    WHEN discount_pct >= 10 THEN 'Good Deal'
    ELSE 'Marginal'
END
WHERE deal_flags->>'graded_by' = 'pattern_match' AND status = 'active';
```
Result: 75 Insane, 55 Steal, 27 Good Deal, 17 Excellent Deal. Daily flips went from 0 → 30 surfaced deals ($22,488 potential profit).

## Pipe Delimiter Bug in daily_flips.py (Discovered 2026-08-08)

`daily_flips.py` used pipe character (`|`) as psql field separator. Many Craigslist listing titles contain pipe characters (e.g., "Gaming PC | RTX 5070 | 32GB RAM"), which broke column parsing and caused `ValueError` crashes in the summary section.

**Fix applied:** Switched to tab delimiter (`\t`) which does not appear in listing titles.

## Tier Vocabulary Drift — 3rd Recurrence (Discovered 2026-08-26)

`daily_flips.py` returned ZERO flips again, while $1,000-profit RTX 5070 Ti builds sat in `marketplace_listings` graded `C` by `pattern_match`. This is the SAME root cause as the Aug 8 "Tier Name Migration Gap" above, recurring a third time (July 5 standardization → Aug 8 backfill → Aug 26 drift).

**Root cause:** the grading engine's active graders (`pattern_match`, `deal_desk_4hr`, `deal_desk_4hr_regrade`, `dealsdesk_5am_batch`) now emit letter grades (`A`/`B`/`C`) and newer labels (`Good Deal`/`Excellent Deal`/`Deal`/`Great`) that the positive WHITELIST (`S`/`SNATCH`/`Steal`/`Insane`) never included. The legacy S/SNATCH/Steal/Insane tiers now only survive on:
- `liquidationelite` pallets (excluded by the `pallet` category filter), and
- `category_fallback` rows (excluded by the `graded_by` filter).

So the whitelist matched nothing → silent "No flips found today."

**Durable fix:** switched `daily_flips.py` from a positive whitelist to a NEGATIVE-TIER BLACKLIST:

```sql
AND lower(deal_tier) NOT IN ('d', 'dropped', 'excluded', 'fair', 'marginal',
    'non-tech', 'overpriced', 'rejected_obsolete', 'rejected_oem', 'watch')
```

Any future grader emitting a NEW positive tier label flows through automatically and cannot silently zero the feed again. The complete known-tier universe is 25 distinct values (from `SELECT DISTINCT deal_tier`): A, B, C, D, Deal, Dropped, DROPPED, Excellent Deal, EXCLUDED, FAIR, GOOD, Good Deal, GREAT, Great Deal, Insane, Marginal, Non-Tech, Overpriced, REJECTED_OBSOLETE, REJECTED_OEM, S, SNATCH, Steal, STEAL, WATCH. Result after fix: 26 flips, $6,726 total potential profit.

**Lesson:** when a "top flips" / money feed returns zero, FIRST check `SELECT deal_tier, COUNT(*) ... GROUP BY deal_tier` and compare against whatever the feed's filter expects. Vocabulary drift is the recurring failure mode here, not a lack of deals.

## Tier Vocabulary Drift — 4th Recurrence (Discovered 2026-08-27 4am)

The negative-tier BLACKLIST silently leaked **plain `REJECTED`** rows into the top-flips feed. The Aug 26 blacklist enumerated `rejected_obsolete` and `rejected_oem` (legacy labels from earlier drift events) but the grader had since begun emitting bare `REJECTED` — **404 active rows**, the 2nd-largest tier after `good_deal`.

**Symptom:** `daily_flips.py` surfaced 8 `REJECTED` listings among its top 30, including negative-profit junk (`SK hynix DDR3` $-2, `Fanxiang SSD` $-16, `GMKtec K8 Plus` $-11, `MINISFORUM UM880` $-7) and a `REJECTED` Lenovo ThinkPad X390 at +$125 (rejected for a non-price reason, still leaking into "top flips").

**Root cause:** exact-match `NOT IN` enumeration is brittle. Every time the grader mints a new negative-label spelling, the blacklist needs another hand-edit. This is the same root cause as the Aug 8 / Jul 5 / Aug 26 events, now on the *blacklist* side instead of the whitelist side.

**Durable fix:** add `rejected` to the `NOT IN` list **and** add a pattern guard `AND lower(deal_tier) NOT LIKE '%reject%'` so any future `rejected_*` variant (`rejected_xxx`, `reject`, etc.) is blocked without another enumeration edit. Verified: re-ran `daily_flips.py`, 8 REJECTED rows gone, total potential profit $2,812 → $2,696 (removed the +$125 X390 offset by the -$59 of negative-profit junk).

**Current tier universe (ecosystem_central, active + price>0, 2026-08-27 4am):** good_deal 1219, rejected 404, marginal 27, great_deal 21, snatch 17, excellent_deal 17, c 14, deal 8, steal 6, a 6, b 1, s 1, dropped 1 (13 distinct).

**Lesson:** a negative blacklist is only as durable as its *patterns*, not its enumeration. For any tier whose negative-ness is semantically obvious (`reject*`, `drop*`, `exclud*`, `marginal`, `non-tech`, `overpriced`, `watch`, `fail`, `pass`, `skip`), block on a `LIKE` prefix/pattern, not a literal string. Reserve exact-match `NOT IN` for single-letter tiers (`d`) where a wildcard would over-match.
