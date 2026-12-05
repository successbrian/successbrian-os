# Storage Form-Factor-Aware Pricing (Sep 2026)

Follow-on to `references/deal-quality-audit-source-tier-and-matcher-fixes.md`. Builds the
system Brian asked for: "find best prices on 2.5 SATA III, NVMe, HDD drives."

## Why: capacity alone is NOT a pricing unit for storage

The old `storage_keys` collapsed every drive to `{capacity}{broad-type}` — so
"2.5" SATA SSD", "M.2 NVMe", and "U.2 NVMe" of the same capacity shared one key.
That is wrong: a 4TB 2.5" SATA SSD (~$275), a 4TB M.2 NVMe (~$400), a 4TB U.2 NVMe
(~$250), and a 4TB 3.5" HDD (~$40) are four different products at four prices.
Conflating them produces both false deals (870 EVO 4TB read $650 bucket → "58% off")
and false silence (no reference at all).

The pricing unit is **form_factor × capacity**, not capacity.

## Canonical form-factor taxonomy

`_storage_ff(title)` returns one of these key prefixes (in this priority order):

1. `u2nvme` — U.2/U.3 enterprise NVMe (`u.2`/`u2`/`u.3`/`u3`)
2. `msata` — mSATA
3. `m2sata` — M.2 with explicit SATA and no NVMe; `m2nvme` — M.2 otherwise
   (M.2 signals: `m.2`/`m2`/`2280`/`2230`/`2242`/`22110`)
4. `sas25` — SAS + SSD (2.5" enterprise); `hdd35` — SAS + HDD (3.5" enterprise)
5. `m2nvme` — bare NVMe (no M.2 marker → assume M.2)
6. `hdd25`/`hdd35` — SATA + HDD, split by `2.5`/`3.5`
7. `sata25` — SATA + SSD (2.5" is the default SSD form factor)
8. `hdd25`/`hdd35` — bare HDD, split by `2.5`/`3.5`

Canonical key = `{ff}-{capacity}` (e.g. `sata25-4tb`, `m2nvme-2tb`, `hdd35-8tb`).
Capacity regex must keep the decimal for enterprise drives: `(\d{1,3}(?:\.\d{1,3})?)\s*(gb|tb)`
→ `3.84tb` is a real capacity (do NOT `strip()` it to `384tb`). A RAM guard mirrors
`ram_keys`: skip any capacity whose ±10-char window matches `(?<!g)ddr[345]|\bram\b|memory|dimm|ecc`
(so "32GB RAM + 1TB SSD" yields only `sata25-1tb`, not a false `sata25-32gb`).

## Curated target-price table (authoritative for storage)

Storage pricing does NOT trust the noisy sold-data pipeline for storage (its names
carry ambiguous form factors). Instead a curated `storage_target_prices` table is the
source of truth, keyed `(form_factor, capacity)` → `market_value`, with a `source` tag:

- `ebay_sold` — anchored to a `price_reference` `sold_weighted_median` / eBay sold row
- `supplier_sold` — anchored to a `sourcing_price_history` `*_sold` row (rdt_*)
- `market_estimate` — curated current used-market value (no sold data exists for that exact SKU)

Build/refresh: `sudo -u postgres python3 /home/dealsdesk/scripts/build_storage_target_prices.py`
(drops + re-seeds; idempotent). 44 rows seeded Sep 2026.

`build_reference_index()` loads `storage_target_prices` AFTER `price_reference_clean` so
the curated target wins over any noisy sold-data storage key: `index[('storage', f'{ff}-{cap}')]`.

Representative targets (used market value, Sep 2026):
- sata25: 256gb $18, 512gb $30, 1tb $55, 2tb $105, 4tb $275, 3.84tb $300 (supplier_sold)
- m2nvme: 256gb $22, 512gb $36, 1tb $65, 2tb $130, 4tb $400 (ebay_sold)
- u2nvme: 3.84tb $250 (supplier_sold), 7.68tb $450
- sas25: 3.84tb $360 (supplier_sold)
- hdd35: 4tb $40 (supplier_sold), 8tb $85, 12tb $120, 14tb $160, 20tb $250
- hdd25: 1tb $35, 2tb $60, 4tb $90

## Result (verified end-to-end)

- Samsung 870 EVO 4TB @ $268 → target $275 = market price (correctly NOT a "58% off" deal)
- Leven JS600 4TB SATA @ $249 → $275 = slight deal
- Intel P4510 4TB U.2 @ $190 → $250 = 24% under = real deal
- 43/46 active storage listings priced; 39 storage MVs corrected off bucket garbage

## Testing note

The canonical extractors (`storage_keys`, `ram_keys`, `gpu_keys`, `_storage_ff`) take
**normalized/lowercase** text — `classify()` lowercases via `_norm()` before calling them.
Ad-hoc tests passing uppercase titles silently get `[]`/wrong keys (looks like "no match",
not "wrong case"). Always lowercase test input, e.g. `storage_keys("samsung 870 evo 4tb sata")`.

## Limitations to keep in mind

- Consumer targets are `market_estimate` (no sold data for those exact SKUs yet) — refresh
  when the weekly pricing pipeline ingests fresh sold comps.
- Enterprise drives (SAS/U.2) have wide price ranges; midpoint estimates only.
- Targets are USED market value, so a "NEW sealed" drive at retail reads as "no flip margin"
  (negative discount) — that's correct for flip purposes, not a bug.
- Some `marketplace_listings.listing_id` values are UUIDs, not bigint — guard `::bigint`
  casts with `listing_id ~ '^[0-9]+$'`.
