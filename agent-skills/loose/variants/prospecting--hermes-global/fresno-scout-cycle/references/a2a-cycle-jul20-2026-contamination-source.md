# Contamination Source Analysis — July 20, 2026

## Finding
All 428 out-of-state contamination records in `oliabo_fresno` pipeline originate from `fresno_auto_route` entry method — NOT from other scout pipelines.

## Breakdown
| State | Count | Entry Method |
|-------|-------|--------------|
| TX | 179 | fresno_auto_route |
| NM | 167 | fresno_auto_route |
| TN | 25 | fresno_auto_route |
| FL | 15 | fresno_auto_route |
| OH | 13 | fresno_auto_route |
| CO | 12 | fresno_auto_route |
| IL | 7 | fresno_auto_route |
| SD | 6 | fresno_auto_route |
| PA | 3 | fresno_auto_route |
| GA | 1 | fresno_auto_route |

## Distinction from oliabo_zoom Pipeline
The `oliabo_zoom` pipeline has significant GA/TX/NM records but is a SEPARATE pipeline. Its contamination:
- GA: 1,263,495 leads
- TN: 609,393 leads  
- TX: 5,332 leads
- NM: 12,910 leads

These do NOT affect `oliabo_fresno` cross-promo analysis.

## Recommendation
Cross-promo threshold violations occur at `oliabo_fresno` level only. Use:
```sql
SELECT UPPER(pl.state), COUNT(*) 
FROM people.pipelines pl 
WHERE pl.pipeline = 'oliabo_fresno' 
AND pl.state IS NOT NULL 
AND UPPER(pl.state) NOT IN ('CA')
GROUP BY pl.state ORDER BY COUNT(*) DESC;
```