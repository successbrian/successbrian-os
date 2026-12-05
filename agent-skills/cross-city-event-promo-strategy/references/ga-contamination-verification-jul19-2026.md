# GA Contamination Verification — Fresno Pipeline (Jul 19, 2026)

## Query Executed
```sql
SELECT COUNT(*), string_agg(DISTINCT p.occupation, '; ')
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
  AND UPPER(p.state) = 'GA'
  AND (p.occupation ILIKE '%wellness%'
       OR p.occupation ILIKE '%fitness%'
       OR p.occupation ILIKE '%mlm%'
       OR p.occupation ILIKE '%network marketing%');
```

## Result
```
0,
```

## Detailed GA Record Found (Non-wellness)
Running without the wellness filter:
```sql
SELECT p.first_name, p.last_name, p.occupation, p.city, p.state
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) = 'GA';
```

Result:
```
Kasey,Swafford-Forrest,Registered Nurse,Clovis,GA
```

## Decision
**Cross-promo NOT viable** — GA contamination count is 1 record (Registered Nurse), not wellness/MLM focused. Threshold (≥10 wellness/MLM leads) not met. Atlanta scout offline with 0 pipeline leads — no cross-promo action required.