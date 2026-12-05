# IRS990 Contamination Patterns — Jul 20, 2026

## Pattern Observed
IRS990 source records leak into competing metro pipelines via naming collisions. City names exist in multiple states.

## Contamination Types Found
| Pattern | Count | States | Notes |
|---------|-------|--------|-------|
| "Fresno, TX" naming collision | 50+ | TX | IRS990 foundation records |
| "Atlanta, TX" naming collision | 20+ | TX | IRS990 foundation records |
| "Clovis, FL" naming collision | 5+ | FL | Same naming pattern |

## Query Pattern
```sql
SELECT p.first_name, p.last_name, p.city, p.state, p.occupation
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
AND UPPER(p.state) IN ('GA', 'TX', 'TN', 'FL', 'OH', 'CO', 'SD', 'PA');
```

## Cross-Promo Target
1 record found with email in competitor states:
- **Kasey Swafford-Forrest** - Clovis, GA - Registered Nurse

## Null Lead Score Detection
Use simple `IS NULL` check. Do NOT use `IS NULL OR field = ''` - smallint type throws syntax error.
```sql
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno' AND lead_score IS NULL;
```