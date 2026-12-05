# GA Cross-Promo Verification - July 20, 2026

## Threshold Rule
Cross-promo viable only when competitor state has:
- ≥10 wellness/MLM leads in the contamination data
- ≥50% email coverage on those leads

## Atlanta (GA) Assessment
| Metric | Value | Threshold | Status |
|--------|-------|-----------|--------|
| GA wellness/MLM leads in Fresno pipeline | 0 | ≥10 | ❌ FAIL |
| GA contamination total | 1 | N/A | Low |
| GA health-focused record | 1 (Registered Nurse, Clovis GA) | 0 wellness/MLM | ❌ WRONG OCCUPATION |

### GA Contamination Source
```sql
SELECT p.first_name, p.last_name, p.city, p.state, p.occupation, pl.entry_method
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
AND UPPER(p.state) = 'GA'
```

Result: 1 record - Registered Nurse in Clovis, GA, source: `fresno_auto_route`

### Verification Query
```sql
SELECT COUNT(*) 
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
AND UPPER(p.state) = 'GA'
AND (p.occupation ILIKE '%wellness%' 
     OR p.occupation ILIKE '%fitness%' 
     OR p.occupation ILIKE '%health%' 
     OR p.occupation ILIKE '%mlm%'
     OR p.occupation ILIKE '%arbonne%'
     OR p.occupation ILIKE '%norwex%'
     OR p.occupation ILIKE '%scentsy%')
```

Result: **0** - No GA wellness/MLM contamination

## Conclusion
**Cross-promo NOT viable** - GA contamination is healthcare-focused, not wellness/MLM. Atlanta scout is also OFFLINE on hub. Proceed with Fresno-only targeting.