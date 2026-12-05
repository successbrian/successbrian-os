# Daily Opportunity Mining Pattern

## Nightly Opportunity Mine Workflow

Every 2am Altair shift mines `altair.opportunity_mine`. Sources include:

| Source | Query Pattern | Example Output |
|--------|--------------|----------------|
| marketplace_listings | `market_value - price > 200` | R740XD server at $899, value $1200-1500 |
| research_insights | `actionable = true AND NOT pursued` | Un-actioned Gemini findings |
| content_ideas | Lead magnets without monetization | Topics needing affiliate products |
| question_engine | Product demand signals | SEO questions with commercial intent |
| mlm_interview | Cross-pollination targets | Systeme.io users who need Got Backup |

## Opportunity Assessment Template

For hardware opportunities (eBay, Craigslist, Facebook):

1. **Check comparables** in `marketplace_listings`:
   ```sql
   SELECT price, market_value, cores, ram_gb, storage_type, seller_feedback
   FROM ecosystem_central.public.marketplace_listings
   WHERE model ILIKE '%R740XD%'
   ORDER BY created_at DESC LIMIT 5;
   ```

2. **Extract specs** from the listing:
   - CPU model and core count
   - RAM capacity and type
   - Storage type (SATA SSD vs NVMe) - CRITICAL for valuation
   - Completeness score (disks included, rails, etc.)

3. **Calculate spread**:
   - `spread = market_value - price`
   - Higher spread = better opportunity
   - Verify SSD type before finalizing (3x value difference)

4. **Insert with correct schema**:
   ```sql
   INSERT INTO altair.opportunity_mine (
     source, source_id, title, price, estimated_value,  -- estimated_value is TEXT
     description, urgency, status, link
   ) VALUES (
     'ebay', 'LISTING_ID', 'Dell R740XD', 899.00, '$1200-1500',
     '24-core Gold 5220, 128GB RAM, 6.6TB storage',
     'pending_brian', 'pending_brian', 'URL'
   );
   ```

## Pitfall: estimated_value Field Type

`altair.opportunity_mine.estimated_value` is a **TEXT field**, not numeric.
Format as `'$1200-1500'` or `'1200 to 1500'`.

`marketplace_listings.price` and `market_value` are **NUMERIC(10,2)**.

Mixing these causes insertion failures.