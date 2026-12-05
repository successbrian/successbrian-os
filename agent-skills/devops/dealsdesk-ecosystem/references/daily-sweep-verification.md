# Daily Sweep Verification — DealsDesk

The 4h/24h sweep prints headline numbers that are **misleading on purpose or by accident** — always verify against the live DB before reporting to Brian/Meghan. This is the recurring cron task (AGENTS.md "Every 24 Hours" cycle).

## DB connection (local, no password — K11-ALPHA)

```bash
psql "dbname=ecosystem_central user=successbrian host=/var/run/postgresql"
```

Deal API: `curl localhost:5050/api/deals` (running on port 5050). Build dashboard: port 15432.

## Key tables

| Table | What it holds |
|---|---|
| `marketplace_listings` | All listings. Key cols: `status`, `deal_tier`, `discount_pct`, `market_value`, `deal_flags` (jsonb), `archived` (bool) |
| `inv_inventory` | Inventory items (referenced by `listing_id`) |
| `sourcing_price_history` | Price history rows |
| `marketplace_listings_archive` | Archive target for dead listings |

## discount_pct convention (critical)

- **Positive** = discount, % below market value (e.g. `82.70` = 82% off → SNATCH/STEAL).
- **Negative** = overpriced, % ABOVE market value (e.g. `-45.16` = 45% over).
- **NULL** = no market value computed yet.

The 10% drop rule (`discount_pct < 10`) therefore catches both overpriced and unvalued items.

## The sweep's tier rollup is misleading — check active-only

The sweep prints `EXCELLENT_DEAL: ~19805 (52%)` because it rolls up **all statuses**, including 35k+ dropped/excluded/ended history. The real shelf is `WHERE status='active'`:

```sql
SELECT deal_tier, count(*) AS n, round(100.0*count(*)/sum(count(*)) over(),1) AS pct
FROM marketplace_listings WHERE status='active' GROUP BY deal_tier ORDER BY n DESC;
```

Healthy active pyramid (Aug 2026 baseline): GOOD_DEAL ~48%, GREAT_DEAL ~22%, EXCELLENT_DEAL ~14%, STEAL ~8%, SNATCH ~4%. A flat or top-heavy active distribution = grading bug.

## Status breakdown (the "total listings" number is dead weight)

```sql
SELECT status, count(*) FROM marketplace_listings GROUP BY status ORDER BY count(*) DESC;
```

Typical: `dropped` dominates (35k+), `excluded` ~1.2k, `active` ~950, then `ended`/`deleted`/`dead`/`scam`/`inactive` tail. "Total listings: 37916" is ~93% dropped history — never report it as live inventory.

## Four anomaly patterns to check every sweep

```sql
-- 1. tier/status sync gap: tiered DROPPED but status stuck 'active'
SELECT count(*) FROM marketplace_listings WHERE status='active' AND deal_tier='DROPPED';
-- → these carry deal_flags auto_drop:true / dropped_by:'4hr_sweep' but status never flipped

-- 2. overpriced-but-high-tier: MV corrected AFTER grading, tier never re-ran
SELECT id,title,price,market_value,discount_pct,deal_tier FROM marketplace_listings
WHERE status='active' AND discount_pct < 0;
-- → deal_flags show market_value_inflated:true + market_value_corrected_from:X

-- 3. unarchived dead weight: dropped but never moved to archive
SELECT count(*) FROM marketplace_listings WHERE status='dropped' AND archived=false;

-- 4. below-threshold active (the sweep's "below 10% threshold" figure)
SELECT count(*) FROM marketplace_listings WHERE status='active' AND discount_pct < 10;
```

Fixes for all four live in DealsDesk's grading engine + sweep script — Altair flags them; Meghan/DealsDesk owns the patch.

## X99 sourcing (the star channel)

Verify X99-relevant active deals via title pattern — these are the highest-margin finds (dual-socket Xeon boards, E5-26xx v1/v2 CPUs):

```sql
SELECT id,title,price,discount_pct,deal_tier FROM marketplace_listings
WHERE status='active' AND (title ILIKE '%x99%' OR title ILIKE '%2670%' OR title ILIKE '%2690%'
  OR title ILIKE '%2680%' OR title ILIKE '%e5-26%') ORDER BY discount_pct DESC NULLS LAST;
```

Expected: SNATCH/STEAL tiers, real 29–82% discounts (E5-2670 v2 @ $8–12, X9DRX boards @ $77).

## Schema-first querying (prevent silent column errors)

**Always inspect `information_schema.columns` before querying unfamiliar tables.** The ecosystem DB uses inconsistent column names:

| Table | Actual columns | Common wrong assumptions |
|-------|----------------|---------------------------|
| `inv_builds` | `build_name`, `acquired_at` | no `name`, no `created_at` |
| `inv_inventory` | `acquired_at` | no `created_at` |
| `marketplace_listings` | `deal_flags` (`jsonb`) | cannot compare `''` with empty string |
| `altair.a2a_messages` | `sender`, `target` | no `source_agent`, no `target_agent` |
| `successbrian_os.outbox` | `source_agent`, `target_agent` | no `recipient` |

### JSON column gotcha
`marketplace_listings.deal_flags` is `jsonb`. Comparing with `''` throws:
```
psycopg2.errors.InvalidTextRepresentation: invalid input syntax for type json
```
Use `IS NOT NULL` or `jsonb` operators instead.

## Script vs DB count discrepancies

The sweep script may include `DROPPED`-tier or dead listings in its reported counts. For real active metrics, always filter:

```sql
SELECT count(*) FROM marketplace_listings 
WHERE status='active' AND deal_tier != 'DROPPED';
```

### Observed deltas (2026-09-07)
- X99 deals: script 10, real-active 4
- Price history: script 1,048, DB 2,993
- Below 10% threshold: script 6, real-active 2

## Stale build triage threshold

Count builds where `updated_at` is >7 days old and `status` not in (`completed`, `cancelled`). Alert Meghan when `READY` builds exceed 10 — indicates handoff/fulfillment gap.
