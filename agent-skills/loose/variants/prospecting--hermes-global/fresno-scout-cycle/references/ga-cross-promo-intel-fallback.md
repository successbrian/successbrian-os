# GA Cross-Promo Intel Query (Verified Jul 20, 2026)

When Atlanta scout is offline, GA wellness/MLM leads in ecosystem_central can inform cross-promo strategy.

## Query Pattern

```sql
SELECT COUNT(*) FROM lead_scraper.oliabo_leads
WHERE UPPER(location_state) = 'GA'
AND (notes ILIKE '%wellness%' OR notes ILIKE '%fitness%' OR notes ILIKE '%health%'
     OR notes ILIKE '%nutrition%' OR notes ILIKE '%arbonne%' OR notes ILIKE '%norwex%'
     OR notes ILIKE '%scentsy%' OR notes ILIKE '%mlm%' OR notes ILIKE '%network%');
```

## Verified Counts (Jul 20, 2026)

| Entity | Count |
|--------|-------|
| GA wellness/MLM records in ecosystem_central | 1,663 |
| GA total records in ecosystem_central | 2,659 |
| GA leads in Fresno pipeline (oliabo_fresno) | 1 |

## Cross-Promo Threshold

- **Minimum for viable cross-promo**: ≥10 GA wellness/MLM leads in target pipeline
- **Current status**: 1 GA lead in Fresno pipeline = BELOW THRESHOLD

## Related Events

- **Women's Wellness & Wealth Expo & Retreat** (Atlanta, GA) - Aug 15, 2026 - COMPETITOR to Dream Big Fresno
- **Atlanta scout status**: OFFLINE (oliabo-atlanta)

## Decision Logic

```
IF (GA leads in target pipeline >= 10) AND (scout_status = ACTIVE) AND (NOT competitor_same_day):
    cross_promo = VIABLE
ELSE:
    cross_promo = NOT_VIABLE
```