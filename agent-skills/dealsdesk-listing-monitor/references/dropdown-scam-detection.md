# Dropdown Scam / Multi-Variation Bait Detection

## Problem
eBay listings with dropdown selectors ("8GB 16GB 32GB") show the top config in the title but price the cheapest variant. The scraper ingests these as "Steal" deals ($110 for "32GB DDR5") when the $110 is actually for the 8GB variant.

## Detection Implemented in Validation Pipeline (`validate_and_promote_listings.py`)

| Signal | Pattern | Action |
|--------|---------|--------|
| **source_id format** | `v1|<base>|<variant>` where `variant != '0'` | REJECT at staging→promotion |
| **Title: multi-capacity** | `\d+\s*(?:GB|TB)\s+\d+\s*(?:GB|TB)\s+\d+\s*(?:GB|TB)` | REJECT at staging→promotion |
| **Title: slash-separated SKUs** | `[A-Z0-9]+(?:-[A-Z0-9]+)?\s*/\s*[A-Z0-9]+(?:-[A-Z0-9]+)?` | REJECT at staging→promotion |

## Rule Order
`dropdown_scam` runs **FIRST** in `VALIDATION_RULES` — before `ram_under_16gb` which would match "8GB" and reject for wrong reason.

## Rejection Reason
`MULTI-VARIATION DROPDOWN SCAM: source_id variant=123 (price = cheapest variant, title = top config)`

## Results (Aug 25 run)
29 dropdown scams rejected in single pipeline pass; test listing `v1|12345|123` — "8GB 16GB 32GB DDR5..." correctly rejected.

## Prevention at Ingestion (Defense in Depth)
- Typo sniper pipeline (`run_typo_sniper_cron.py`) now preserves raw `v1|...` itemId in `source_id` instead of stripping to numeric only
- Browse flips fallback (`ebay_browse_flips_fallback.py`) preserves raw itemId
- DB trigger `trigger_exclude_listing` on `marketplace_listings` also blocks on `source_id` pattern

## Test Cases
```python
# source_id detection
assert is_dropdown_scam('v1|12345|123', 'any title') == True
assert is_dropdown_scam('v1|12345|0', 'any title') == False  # variant 0 = base product

# Title multi-capacity detection
assert is_dropdown_scam('', '8GB 16GB 32GB DDR5') == True
assert is_dropdown_scam('', '1TB 2TB 4TB NVMe') == True
assert is_dropdown_scam('', '16GB RAM') == False  # single capacity

# Slash-separated SKU detection
assert is_dropdown_scam('', 'E5-2690V2/2695V2') == True
assert is_dropdown_scam('', 'RTX A3000 / A4000') == True
assert is_dropdown_scam('', 'Xeon E5-2650 v4') == False
```