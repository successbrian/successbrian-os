# Ecosystem Central GA Wellness/MLM Query (Jul 20, 2026)

## Query Pattern
**IMPORTANT**: Use ecosystem_central for GA wellness/MLM leads, not people_unified.

```sql
-- GA wellness/MLM leads in ecosystem_central (notes column)
SELECT COUNT(*) FROM lead_scraper.oliabo_leads
WHERE UPPER(location_state) = 'GA'
AND (notes ILIKE '%wellness%' OR notes ILIKE '%fitness%' OR notes ILIKE '%health%'
     OR notes ILIKE '%nutrition%' OR notes ILIKE '%arbonne%' OR notes ILIKE '%norwex%'
     OR notes ILIKE '%scentsy%' OR notes ILIKE '%mlm%' OR notes ILIKE '%network%');
```

## Verified Count
**1,663 GA wellness/MLM leads** available in ecosystem_central (not 1,586 as previously documented).

## Cross-Promo Implication
Even with 1,663 GA wellness/MLM leads available, cross-promo remains **NOT VIABLE** because:
- Atlanta has competitor Women's Wellness & Wealth Expo on Aug 15, 2026
- Same-day conflict with Dream Big Fresno

## Script Integration
Add to autonomous cycle scripts:
```python
# ecosystem_central Fresno metro query
eco_sql = """SELECT COUNT(*) FROM lead_scraper.oliabo_leads 
    WHERE UPPER(location_city) IN ('FRESNO','CLOVIS','MADERA','VISALIA','TULARE','HANFORD')
    AND UPPER(location_state) = 'CA';"""
eco = query_ecosystem_central(eco_sql)

# ecosystem_central GA wellness/MLM query  
ga_sql = """SELECT COUNT(*) FROM lead_scraper.oliabo_leads
    WHERE UPPER(location_state) = 'GA'
    AND (notes ILIKE '%wellness%' OR notes ILIKE '%fitness%' OR notes ILIKE '%health%'
         OR notes ILIKE '%nutrition%' OR notes ILIKE '%arbonne%' OR notes ILIKE '%norwex%'
         OR notes ILIKE '%scentsy%' OR notes ILIKE '%mlm%' OR notes ILIKE '%network%');"""
ga = query_ecosystem_central(ga_sql)
```

See `scripts/oliabo-fresno-autonomous-cycle-verified-jul20.py` for complete implementation.