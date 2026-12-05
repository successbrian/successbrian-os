# eBay Dropdown Scam Detection

## The Problem
eBay sellers list "Open Pack" or multi-capacity LOT SKUs (e.g., "Samsung 870 EVO 2.5\" 250GB 500GB 1TB 2TB 4TB 8TB") at the price of the smallest variant. The title mentions 4TB but the actual price is for 250GB/500GB. These pass keyword-based TRACKED searches because the title contains "4TB".

## Canonical Example (Sep 4, 2026)
```
Item: Open Pack - Samsung 870 EVO 2.5" 500GB 1TB 2TB 4TB SATA III 3D NAND Internal SSD
Price: $109.99  (this is the 250GB/500GB Open Box price, NOT a 4TB SSD price)
URL: https://www.ebay.com/itm/397640124645
Real market: Samsung 870 EVO 4TB = $379-425
```
At $109.99, this listing is 70% below the real 4TB SSD price — a classic dropdown scam.

## The Filter (`detect_dropdown_scam()` in dealsdesk_agent.py)

Two strategies:

### 1. Capacity-vs-Price Mismatch
If the title mentions a specific capacity and the price is below the realistic floor for that capacity:
- 4TB SSD at <$150 → scam (real price: $280+)
- 2TB SSD at <$80 → scam (real price: $185+)
- 1TB SSD at <$40 → scam (real price: $95+)

### 2. Multi-Capacity LOT Heuristic
If the title lists multiple capacities (e.g., "250GB 500GB 1TB 2TB 4TB 8TB") and the price is below the floor for the highest capacity claimed:
- LOT with 4TB → price must be >= $280 (Samsung 870 EVO floor)
- LOT with 8TB → price must be >= $550 (Samsung 870 QVO floor)

Triggers: "open pack", "lot", "open pack -"
Detection logic:
```python
if has_high_cap and has_small_cap:
    if "8tb" in title_lower and price < 550: return True
    if "4tb" in title_lower and price < 280: return True
    if "2tb" in title_lower and price < 185: return True
```

## Integration
Called in `scan_cycle()` after BLOCKLIST and is_accessory checks, before the `max_price` threshold:
```python
if detect_dropdown_scam(r["title"], r["price"], max_price):
    continue
```

## Price Floors Reference (used for both scam detection and TRACKED max_price)
| SSD | Real New | Real Used | Flip Threshold | Scam Floor |
|-----|----------|-----------|----------------|------------|
| Samsung 870 EVO 4TB | $450-550 | $379-425 | $325 | $280 |
| Samsung PM1643 4TB | $500-600 | $350-450 | $350 | $280 |
| Intel D7-P4510 4TB | $400-500 | $250-350 | $300 | $250 |

## Test Cases
Run: `python3 /tmp/hermes-verify-dealsdesk.py`
- Scam $109.99 Open Pack 4TB → BLOCKED
- Scam $180 LOT (250GB-8TB) → BLOCKED
- Real $379 Samsung 870 EVO 4TB → PASS
- Real $268 Samsung 870 EVO 4TB → PASS
- 4TB at $149 → BLOCKED (below $150 floor)
- 4TB at $150 → PASS (at threshold)

## Pitfall
The eBay Browse API returns the BASE price from a dropdown SKU. There is no way to detect via the search API whether the seller has a 4TB variant at a different price. You must use price-capacity cross-validation — if the price doesn't make sense for the capacity in the title, flag it.
