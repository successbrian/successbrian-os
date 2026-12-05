# GA Cross-Promo Threshold Verification — July 19, 2026

## Situation
Atlanta scout is offline (status: offline, expired heartbeat). GA contamination in Fresno pipeline was checked for cross-promo viability.

## Query Results

### GA Contamination Count
```sql
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) = 'GA'
-- Result: 1
```

### GA Wellness/MLM Leads Count
```sql
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) = 'GA'
AND (p.occupation ILIKE '%wellness%' OR p.occupation ILIKE '%fitness%'
     OR p.occupation ILIKE '%health%' OR p.occupation ILIKE '%nutrition%'
     OR p.occupation ILIKE '%massage%' OR p.occupation ILIKE '%mlm%'
     OR p.occupation ILIKE '%arbonne%' OR p.occupation ILIKE '%herbalife%'
     OR p.occupation ILIKE '%scentsy%' OR p.occupation ILIKE '%pampered%'
     OR p.occupation ILIKE '%plexus%' OR p.occupation ILIKE '%itworks%')
-- Result: 0
```

### GA Record Detail
| Name | Occupation | City | State | Wellness/MLM? |
|------|------------|------|-------|---------------|
| Kasey Swafford-Forrest | Registered Nurse | Clovis | GA | No (healthcare) |

## Decision Matrix
| Metric | Value | Threshold | Status |
|--------|-------|-----------|--------|
| GA Contamination Leads | 1 | >=10 wellness/fitness/MLM | FAIL |
| Wellness/MLM in GA | 0 | >=10 | FAIL |
| Email Coverage (GA) | unknown | >=50% | N/A |

## Conclusion
**Cross-promo NOT viable.** GA contamination contains only 1 record (Registered Nurse), which is healthcare-focused, not wellness/MLM. The threshold of >=10 wellness/fitness/MLM leads was NOT MET. Do NOT initiate cross-promo workflows to Atlanta.

## Related References
- `cross-city-event-promo-strategy` — Strategy for handling same-day competitor events
- `aug15-event-conflict-analysis.md` — Documents the competitor event timing
- `atlanta-scout-status-jul19-verified.md` — Atlanta scout offline status