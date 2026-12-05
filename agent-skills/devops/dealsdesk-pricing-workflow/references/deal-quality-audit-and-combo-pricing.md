# Deal-Quality Audit + Combo Pricing — classifier & routing pitfalls (Sep 2026)

Session: whole-database DealsDesk audit across 39,284 rows (marketplace_listings +
staging + deal_pipeline). Script: `/home/dealsdesk/scripts/whole_database_audit.py`
→ `public.deal_quality_audit`. Run `sudo -u postgres python3
/home/dealsdesk/scripts/whole_database_audit.py`. Idempotent (DROP+CREATE audit table).

## Classifier regex pitfalls (each caused a false classification; all verified fixed)

1. **GDDR5/GDDR6 read as system RAM.** `ddr[345]` matches the "ddr5" inside "gddr5".
   Use negative lookbehind: `(?<!g)ddr([345])`.

2. **Bare GPU tokens match NIC/mobo model suffixes.** `t4\b` matched "I350-T4" (a NIC)
   and "X10DRI-T4+" (a motherboard); `p40\b`/`m40\b` matched a "heat dissipation mount
   for p40". Keep full `tesla\s*[a-z]\d+` ("tesla t4/k80/p40/m40/v100/p100") as the
   token; drop bare `t4|p40|p100|v100|a100|h100|l40`.

3. **RAM capacity cartesian product.** "16GB DDR4 RAM 256GB M.2 SSD" produced `ddr416gb`
   AND a false `ddr4256gb` (256GB is the SSD). Fix: adjacency + storage-guard — a
   capacity immediately followed by `ssd|nvme|m\.2|hdd|sata|sas|u\.2` is storage, not
   RAM; otherwise require a RAM hint (`(?<!g)ddr[345]|ram|memory|dimm|ecc`) in a small
   window. Handles both "16GB DDR4" and "DDR4 16GB" orders.

4. **"I/O Shield Included" / "w/ bracket" mislabels the item.** A motherboard with
   "I/O Shield Included" is NOT an I/O shield. Guard: skip `io_shield` and
   `mounting_part` commodity matches when the title contains `included|comes with|w/`.

5. **"Socket Protector Cover" not caught** by `socket\s*cover` or `protection\s*cover`.
   Use `socket\s*(?:protector\s*)?cover|socket\s*protector|protector\s*cover`.

6. **Underscore-SKU ECC missed.** `\becc\b` fails on `ddr4_ecc_reg_16gb` because `_` is
   a word char. Use `(?<![a-z0-9])ecc(?![a-z0-9])`.

7. **2-digit Z-chipsets missed.** `z\d{3}\b` misses Z87/Z97/Z68/Z77. Use `z\d{2,3}\b`.

8. **Compatibility descriptors.** "cooler for X79/X99" and "for sTRX4 TR4 EPYC" describe
   socket compatibility, not the item; the extractor matched `x79`/`x99` as a motherboard.
   Signal: `for` before a socket/chipset token. These belong in the "do not auto-write"
   set — require per-row review.

## Canonical reference keys (per type)

- cpu: `epyc7302`, `e52650v2`, `i74790`, `xeongold6230`
- ram: `ddr416gbecc`, `ddr332gbecc` (gen + capacity + ecc flag)
- storage: `1tbnvme`, `256gbssd`, `2tbhdd`, `870evo4tb`
- gpu: `rtx3060`, `teslat4`, `a2000`, `titanx`
- motherboard: `x9drwif`, `h12ssli`, `mz32ar0`, `z790`
- psu: wattage; nic: `x520`, `i350`

Matching rules: (a) purity filter — reject any reference row that parses to multiple
component types; (b) prefer most-specific (longest) key; (c) keep the conservative
(min) price across duplicate keys.

## Routing rules

- `small_part` (charger, cable, caddy, tray, I/O shield, bracket, socket cover, fan,
  enclosure, heatsink, key lock) → `regular_buyer` route (sourcing_suppliers with
  matching category_focus), never spend eBay API tokens re-verifying these.
- `lot` / `assorted parts` → bulk buyer, manual sort.
- `component` / `combo` (complete sum) → `verify_sold_comp` (worth tokens).
- `system` / partial combo → hold, needs full component breakdown.
- `dropdown_scam` → exclude (detect_dropdown_scam floors, from dealsdesk-listing-monitor).

## Safe source-data cleanup (only these two are safe without per-row review)

1. `dropdown_scam` rows → `status='excluded'`, `excluded_reason='dropdown_scam'`.
2. small parts mispriced as components (MV >= $80) → `market_value=NULL`,
   `discount_pct=NULL` (NULL = unknown beats a wrong component price).

Always snapshot first and verify diffs:
```sql
CREATE TABLE marketplace_listings_audit_backup_<date> AS
  SELECT id, status, market_value, discount_pct, market_value_updated_at,
         deal_notes, excluded_reason, deal_tier, flip_tier FROM marketplace_listings;
-- after the UPDATE, confirm only the intended rows moved:
SELECT count(*) FILTER (WHERE ml.status IS DISTINCT FROM b.status),
       count(*) FILTER (WHERE ml.market_value IS DISTINCT FROM b.market_value)
FROM marketplace_listings ml JOIN marketplace_listings_audit_backup_<date> b ON b.id=ml.id;
-- rollback if wrong:
UPDATE marketplace_listings ml SET status=b.status, market_value=b.market_value, ... FROM backup b WHERE ml.id=b.id;
```

## Verification note

The classifier functions expect lowercased input (classify() lowers via `_norm` first).
Test them through `classify()`/`detect_components()` for integration, or pass lowercase
strings to the raw `*_keys()` extractors — passing uppercase to the raw extractors gives
false failures (regexes are lowercase).
