# R740XD Decision Matrix — July 10, 2026 Session

## Quick Deal Assessment Pattern (Updated)

When user mentions a hardware listing:
1. **Check `ecosystem_central.public.marketplace_listings`** for comparable configs
2. **Extract key specs** and map to tracked models (cores, RAM, storage type)
3. **Calculate spread** against market_value using TWMA formula
4. **Insert to `opportunity_mine`** with estimated_value, urgency, status='pending_brian'
5. **Verify SSD/NVMe type** for accurate valuation (SATA vs NVMe = 3x value difference)

## Decision Matrix (July 10, 2026)

| Price Point | Config | Net Spread | Completeness | Best For |
|-------------|--------|------------|--------------|----------|
| $150-365 | R730XD 12-20 core, 16-128GB | $160-375 | Incomplete (RAM often missing) | Learning, scraping offloaded |
| $680 | R740 36-core Gold 6154 | $320 | Unknown spec (ask seller) | Training if RAM/storage present |
| $780 | R740XD 40-core NVMe | $220 | Complete | Inference + storage |
| $899 | R740XD 24-core, 128GB, 6.6TB SSD | $300-600 | Complete ✓ | LLM training (storage + cores) |

## SSD Type Valuation (per TB)

- **Enterprise SATA SSD (600GB)**: ~$30-40/TB = $200-250 for 6.6TB
- **NVMe SSD (600GB)**: ~$60-80/TB = $400-500 for 6.6TB  
- **Bulk discount**: 11-drive configs get ~10% discount vs individual pricing

## Key Decision Factors

1. **Completeness trumps raw spread** - A $899 complete system beats a $365 incomplete one
2. **Storage type matters** - NVMe doubles the value vs SATA
3. **Ask seller for SSD model numbers** before deciding