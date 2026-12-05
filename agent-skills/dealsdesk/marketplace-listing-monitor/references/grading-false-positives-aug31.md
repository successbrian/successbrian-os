# Grading False-Positive Audit — Aug 31 2026

Verified against `ecosystem_central.public.marketplace_listings` during the 2026-08-31 daily sweep. Three new live failure modes beyond the existing SKILL.md pitfalls #8–#15.

## 1. Accessory listings matched to the parent GPU's `market_value` → fake STEAL/SNATCH

`ebay_typo_sniper` prices fan shrouds / cooling kits / turbo fans against the actual GPU's comp, producing 80–96% "STEAL" discounts on $20–40 accessories. Extends pitfall #8 ("I/O shield/backplate/bracket mispriced") — same class, broader keyword set, still graded STEAL while active.

Evidence (both ACTIVE):
- `id 807654` "For NVIDIA RTX A2000 12GB Turbo Fan" — price $23.20, market_value $644.00, discount 96.4%, STEAL (a fan, not the $644 GPU).
- `id 807653` "Tesla M40 Fan Shroud Mounting" — price $38.98, market_value $196.00, discount 80.1%, STEAL.

Detection:
```sql
SELECT id, title, price, market_value, deal_tier, status
FROM marketplace_listings
WHERE title ~* '(fan|shroud|cooling|bracket|adapter|kit|blower)'
  AND market_value > price*4;
```

Fix: accessory/GPU disambiguation gate — titles containing fan/shroud/cooling/bracket/adapter/kit/blower must be priced against the accessory's own comps, never the GPU's. Distinct from the jawa.gg comp bugs (#11/#13/#14): here the comp is a genuine GPU price matched to the wrong product.

## 2. `flip_tier` column contaminated with hardware keyword tokens

The keyword tagger writes matched model names into `flip_tier` instead of a tier:

| flip_tier value | count |
|---|---|
| tesla_m40 | 15 |
| rtx_a2000 | 6 |
| ddr4_ecc_32gb | 3 |
| epyc_7402 | 2 |
| mz32_ar0 | 1 |

Legit `flip_tier` vocab is WATCH / REJECT / SNATCH / BUY; anything else is a leak. Also **601/908 (66%) active listings have `flip_tier = NULL`** — the flip engine hasn't graded most active inventory.

Detection:
```sql
SELECT flip_tier, count(*)
FROM marketplace_listings
WHERE flip_tier IS NOT NULL
GROUP BY 1 ORDER BY 2 DESC;
```

The leaked GPU tokens (`tesla_m40`, `rtx_a2000`) are themselves a signal of the accessory false-positive above — those rows are mostly fan shrouds/cooling kits.

## 3. UPPERCASE_UNDERSCORE tier names are semantically inverted vs discount severity

Active listings, avg `discount_pct` by tier (Aug 31 2026):

| tier | avg discount | count (active) |
|---|---|---|
| SNATCH | 69.0% | 41 |
| STEAL | 61.7% | 74 |
| GREAT_DEAL | 36.9% | 136 |
| EXCELLENT_DEAL | 26.9% | 129 |
| GOOD_DEAL | 17.3% | 484 |
| DEAL | 11.7% | 10 |

"EXCELLENT" grades BELOW "GREAT" despite the name implying higher. The ladder labels don't map to discount severity.

Consequence: the daily sweep's headline "EXCELLENT_DEAL: 19,796 (52%)" aggregates all 37,747 historical rows — 35,513 of which are dropped/dead. Among ACTIVE listings EXCELLENT_DEAL is only 129 (14%). When reading any sweep/report tier count, re-query `WHERE status='active'` and trust `discount_pct` over `deal_tier`.

## Hand-off

Pushed to `dealdesk` via `ecosystem_central.altair.knowledge_bridge` (urgency='critical', id 10640) on 2026-08-31. The accessory-disambiguation gate and the flip_tier column fix are DealsDesk grading-engine tasks, not infra.
