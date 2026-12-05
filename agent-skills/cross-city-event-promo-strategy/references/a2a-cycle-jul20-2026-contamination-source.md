# Cross-City Event Contamination Source — July 20, 2026

## Key Finding
All out-of-state contamination in `oliabo_fresno` pipeline is from **`fresno_auto_route`** (auto-ingestion), NOT from other scout pipelines.

## Contamination Distribution (oliabo_fresno only)
| State | Wellness/MLM Leads | Cross-Promo Viable? |
|-------|-------------------|---------------------|
| TX | 0 | NO - auto_route contamination |
| NM | 0 | NO - auto_route contamination |
| TN | 0 | NO - auto_route contamination |
| GA | 0 | NO - 1 healthcare record only |
| All states | 0 | NO - threshold not met |

## Distinction from oliabo_zoom
The `oliabo_zoom` pipeline has:
- GA: 1,263,495 leads
- TN: 609,393 leads

But these are in a SEPARATE pipeline and do NOT affect `oliabo_fresno` cross-promo analysis.

## Query Pattern
```sql
SELECT UPPER(pl.state), COUNT(*)
FROM people.pipelines pl
WHERE pl.pipeline = 'oliabo_fresno'
AND pl.state IS NOT NULL
AND UPPER(pl.state) NOT IN ('CA')
GROUP BY pl.state ORDER BY COUNT(*) DESC;
```