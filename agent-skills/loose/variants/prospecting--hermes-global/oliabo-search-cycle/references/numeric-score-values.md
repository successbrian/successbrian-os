# Numeric Lead Score Values (Jul 19, 2026)

## Discovery
During the Fresno cycle verification, lead_score values in `people.pipelines` were found to be integers, not string tier labels.

## Observed Score Values
| Value | Frequency | Interpretation |
|-------|-----------|------------------|
| 80 | Hot tier | Top prospects |
| 70 | Warm tier (high end) | Warm prospects |
| 55 | Warm tier | Warm prospects |
| 50 | Warm tier (low end) | Warm prospects |
| 40 | Low tier | Lower priority |
| 39 | Low tier (edge case) | Single record |
| NULL | 1,166 | Unassigned/thatsthem contamination |

## Queries That Work
```sql
-- Hot leads (80+)
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno' AND lead_score >= 80;

-- Warm leads (50-79)
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno' AND lead_score >= 50 AND lead_score < 80;

-- Low leads (<50, excluding null)
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno' AND lead_score < 50 AND lead_score IS NOT NULL;
```

## Queries That FAIL
```sql
-- This FAILS - lead_score is smallint, not text
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno' AND lead_score = 'hot';
```

## Recommendation
Use numeric thresholds (>=80, >=50, <50) instead of string labels when querying lead scores.