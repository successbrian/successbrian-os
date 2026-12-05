# Hardware Valuation Script Patterns — July 10, 2026

## Quick Price Check Pattern

```bash
# Check comparable listings in marketplace
psql -d ecosystem_central -c "
SELECT price, market_value, deal_tier, LEFT(title,60) as title 
FROM public.marketplace_listings 
WHERE (title ILIKE '%R740%XD%' OR title ILIKE '%R730%XD%') 
  AND market_value IS NOT NULL
ORDER BY price ASC 
LIMIT 20;"
```

## Opportunity Insert Pattern

```sql
-- Note: estimated_value is TEXT, not numeric
INSERT INTO public.opportunity_mine (agent_name, category, title, description, estimated_value, urgency, status) VALUES (
  'dealsdesk',
  'Server Hardware',
  'Dell PowerEdge R740XD 2x Gold 5220 128GB 11x 600GB SSD',
  'Found on eBay via Vantage Point ITAD seller. Asking $899 OBO. Seller 99.5% positive. Need to verify if SSDs are NVMe or SATA.',
  '1200 to 1500',
  'high',
  'pending_brian'
);
```

## Server Valuation Multipliers

| Component | Baseline | SATA SSD | NVMe SSD |
|-----------|----------|----------|----------|
| 600GB drive | ~$30-40/TB | $20-25/drive | $40-55/drive |
| 11-drive config | +10% bulk | ~250 per drive | ~500 per drive |
| Gold 5220 CPU | $150-200/cpu | - | - |
| 128GB RAM | $200-300 | - | - |

## Decision Quick Reference

- **Spread > $300**: Strong buy candidate
- **Completeness + spread**: Prefer complete systems over cheapest
- **SSD type unknown**: Must ask seller before final valuation
- **Seller >99% + 5+ items**: Trust for larger purchases