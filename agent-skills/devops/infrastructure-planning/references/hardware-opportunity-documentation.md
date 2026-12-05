# Hardware Opportunity Documentation Workflow

## When to Use
After identifying a hardware listing as a potential opportunity (e.g., eBay server underpriced vs market).

## Complete Workflow Pattern

### 1. Check Comparables First
```sql
SELECT price, market_value, cores, ram_gb, storage_type 
FROM ecosystem_central.public.marketplace_listings 
WHERE model ILIKE '%R740XD%' OR model ILIKE '%R730XD%'
ORDER BY created_at DESC LIMIT 10;
```

### 2. Extract Key Specs from Listing
- Cores (Gold 5220 = 24 cores, Gold 6148 = 40 cores)
- RAM (critical for valuation - 128GB adds $200-400 vs 64GB)
- Storage type (SATA vs NVMe = $200-400 value delta)
- Seller reliability (positive feedback %, items sold)

### 3. Calculate Spread
- Spread = market_value - price (higher = better opportunity)
- Prioritize completeness score (7/10+ preferred)
- Check how long listing has been live

### 4. Insert to opportunity_mine
```sql
INSERT INTO opportunity_mine (
  source, source_id, title, price, estimated_value, 
  description, urgency, status, link
) VALUES (
  'ebay', '1234567890', 'Dell R740XD Server', 
  899.00, '$1200-1500', '24-core Gold 5220, 128GB RAM, 6.6TB storage',
  'pending_brian', 'pending_brian', 'https://ebay.com/itm/...'
);
```

### 5. Document in Daily Memory
Create file at `~/.hermes/profiles/altair/memory/YYYY-MM-DD-short-name.md` with:
- Full spec comparison table
- Seller details (positive feedback, items sold)
- Listing end time
- Valuation rationale

### 6. Update Tracking Tables
Add entry to `altair.hardware_targets` with notes about opportunity.

## Pitfall: estimated_value is TEXT
```sql
-- WRONG (will fail)
INSERT INTO opportunity_mine (estimated_value) VALUES (1200);

-- CORRECT
INSERT INTO opportunity_mine (estimated_value) VALUES ('$1200-1500');
```

## Pitfall: Timing Matters
- End times are in listings
- Use `NOW() + INTERVAL '6 days'` format to track urgency
- Document end time in memory file for future reference

## Valuation Multipliers (July 2026)
- NVMe premium: +$200-400 vs SATA
- 128GB RAM: +20-30% vs 64GB
- Seller >99% positive + 5+ sales: trust for larger purchases
- 40-core CPUs: +20-30% vs 24-core