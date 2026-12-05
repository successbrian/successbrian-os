# Procurement Analysis — Aug 29, 2026

## Current Pricing (Verified from DB)

| Component | Last Seen | Source | Date |
|-----------|-----------|--------|------|
| GMKtec K12 barebone (Ryzen 7 H255, 780M) | $379.99 | GMKtec.com live | Aug 8 |
| GMKtec K6 7840HS barebone | $380.00 | eBay BIN | Aug 8 |
| GMKtec M6 Ultra 7640HS barebone | $269.99 | GMKtec.com | Aug 6 |
| FIREBAT MN56 barebone | UNAVAILABLE | Multi-source check | Aug 2026 |
| DDR5 64GB kit (2x32GB) 5600MHz SODIMM | $920.00 | Newegg | Aug 8 |
| DDR5 128GB kit (2x64GB) 5600MHz SODIMM | $1,349.99 | Crucial | Aug 8 |

## Key Findings

### hardware_listings is EMPTY
- `hardware_listings` has 0 rows despite `mini_pc_tracker.py` existing
- Scraper last ran Aug 8, 2026 — 21 days ago as of Aug 29
- `mini_pc_tracker.py` defines specs and tracking but isn't being called by any cron
- DealsDesk must investigate why the tracker isn't firing

### K12 at $250 Target is Unreachable
- Fleet procurement rules confirm: Ryzen 7 7840HS (MONEY CHIP) target = **$300-400/barebone**
- K12 barebone at $379.99 = at the floor of MONEY CHIP range
- $250 target = 52% below current MSRP — speculative, not actionable
- Wave 2 scenario at $250/machine is a bad bid, not a real buying opportunity

### DDR5 64GB Single-Stick Does NOT Exist
- Market only has 2x32GB kits at $920
- There is no single 64GB SODIMM stick available
- Planning at $150-200 per 64GB stick is invalid — real cost is $460+ per 64GB (kit)
- For 6-machine setup: 6x 64GB = 6 kits = **$2,760 minimum for RAM alone**

### FIREBAT MN56 Off-Market
- Zero listings across firebatpc.com, Amazon, eBay as of Aug 2026
- No sourcing path exists at any price
- Remove from procurement planning until stock returns

### GMKtec M6 Ultra = Best Near-Term Buy
- $269.99 barebone (7640HS, Zen 4, DDR5, USB4)
- Only component near target price range
- Alternative to K12 if price sensitivity is critical

### AOOSTAR GEM12 = Better Architecture for Fleet
- Fleet procurement rules rank AOOSTAR GEM12 (#1) above GMKtec K8 Plus (#2)
- Target: $300-350 for 7840HS/8845HS + OCuLink + Dual 2.5GbE
- Check availability before committing to K12 family

## Scenario Math (Verified)

| Scenario | Setup | Total | Status |
|----------|-------|-------|--------|
| Wave 1: 2x K12 at $1,100/pair | 2x @ $550 | $1,100 | ❌ Above market ($379.99/unit) |
| Wave 2: 2x K12 at $250/machine | 2x @ $250 | $500 | ❌ Unreachable target |
| FIREBAT MN56 at $550 | 1x @ $550 | $550 | ❌ No availability |
| Combined 6-machine | 4xK12 + 2xFIREBAT + 6x64GB | $3,150 | ❌ Multiple blockers |

## Action Items for DealsDesk

1. **Fix `mini_pc_tracker.py` cron** — not firing since Aug 8. Add to system crontab or investigate why the script isn't running.
2. **Stop planning DDR5 64GB single sticks** — budget for 2x32GB kits only.
3. **Update K12 target to $350** — realistic floor based on MONEY CHIP rules.
4. **Watch GMKtec M6 Ultra at $269.99** — only real near-target option.
5. **Monitor AOOSTAR GEM12 availability** — ranked #1 in fleet procurement rules.
