# Deal-Quality Audit + Reference Rebuild (Sep 2026)

Whole-database audit of `marketplace_listings` + a clean price-reference rebuild. Goal: verify market_value, classify component vs small-part vs combo vs system vs lot, and route small parts to regular buyers instead of burning eBay API tokens.

## Scripts

- `/home/dealsdesk/scripts/whole_database_audit.py` — classifies every listing and prices combos by summing separately-matched components; writes `public.deal_quality_audit` (idempotent, recreated each run). Run: `sudo -u postgres python3 whole_database_audit.py`.
- `/home/dealsdesk/scripts/rebuild_price_reference.py` — consolidates 3 source tables into `public.price_reference_clean`. Run the same way.

## Clean reference table (`public.price_reference_clean`)

Columns: `component_type, canonical_key, label, price, min_price, max_price, sample_count, source` (PK = type+key).

Build: canonicalize each source row (from `dealsdesk.price_reference`, `price_snapshot_log`, `sourcing_price_history`) via the audit extractors, then REJECT:
- rows that are not a PURE single component (combos, full systems, kits, lots, pairs, bundles — anything matching `combo|bundle|kit|lot|pair|set|x N|N x|with|+`)
- junk/placeholder (`pwr-cord`, `po-\d`, `test`, `engineering sample`, `socket/protection cover`)
- prices below a per-type floor (cpu 3, ram 2, gpu 10, storage 3, mobo 5, psu 5, nic 3)

Aggregate the MEDIAN price per (type, key). Median fixes single-source outliers (e.g. "2TB NVMe $26" → median $239.49 across 19 samples). The audit's `build_reference_index()` reads this clean table (falls back to raw 3-table min-price only if empty).

## Canonical-matching pitfalls (all observed; all fixed in the audit script)

1. **Bare GPU tokens match NIC/mobo suffixes** — "I350-**T4**", "X10DRI-**T4+**" contain `t4`. Require `tesla`/`rtx`/`gtx`/`quadro`/`titan` context for short GPU models; drop bare `t4`/`p40`/`p100`/`v100`/`m40`/`k80`/`a100`/`h100`/`l40`.
2. **`gddr5`/`gddr6` reads as system RAM** — use negative lookbehind `(?<!g)ddr[345]`.
3. **RAM cartesian product** — "16GB DDR4 RAM 256GB M.2 SSD" → both capacities × the ddr gen. Fix: a capacity immediately followed by a storage token (`m.2`/`ssd`/`nvme`/`hdd`/`sata`/`sas`) is storage, not RAM.
4. **"I/O Shield / bracket INCLUDED" is an attribute, not the item** — skip the small-part classification when `included|comes with|w/` is present.
5. **"for X79/X99" compatibility descriptors** — "cooler for X79 X99" is not a motherboard.
6. **typo_sniper title suffix** — "… for sale — ddr4_ecc_32gb typo snipe @ $20 (MV $156)" pollutes extraction. Strip everything from " for sale"/" — "/" - " onward when "typo snipe" is present.
7. **ECC in underscore-SKUs** — `\becc\b` misses `ddr4_ecc_reg_16gb` (underscore is a word char). Use `(?<![a-z0-9])ecc(?![a-z0-9])`.
8. **2-digit Z-chipsets** — `z\d{3}` misses Z87/Z97/Z68/Z77. Use `z\d{2,3}`.

## Combo partial-sum rule

Only set a combo's `reference_mv` when ALL detected components have a reference. Partial sums (found 1 of 3) → `reference_mv=NULL` + a `partial_combo_missing` flag, never written as the combo's value.

## Still-open matcher gaps (blocking safe MV auto-write)

- Full PCs/laptops priced as a single GPU ("Gaming PC RTX 3060 Ti", "Acer Nitro … RTX 4060") — need full-system detection.
- Multi-capacity dropdowns ("870 EVO 250GB…8TB") — exclude `is_multi_variation`.
- SSD mis-keyed as HDD ("870 EVO 4TB SATA" → "4tb hdd" = $70).
- A bad source value: price_snapshot_log "RTX 4060 Ti 16GB" = $722 (hierarchy-estimate inflation).

## Safe source-data correction

Only these are unambiguously safe to write (after `CREATE TABLE marketplace_listings_audit_backup_<date> AS SELECT …`):
- dropdown scams → `status='excluded'`, `excluded_reason='dropdown_scam'`
- small parts with component-priced MV ≥$80 → `market_value=NULL`, `discount_pct=NULL` (unknown beats wrong)

Everything else is gated on a confident clean reference + single-component + not-lot + not-typo-sniper, and is still risky due to the open gaps above.

## Verification

Ad-hoc (no pytest in `/home/dealsdesk`): a temp script asserting the clean table exists, the 2TB-NVMe outlier is fixed, `build_reference_index` reads the clean table, sniper-strip + lot-detection + combo + scam-floor behavior. 8/8 assertions.
