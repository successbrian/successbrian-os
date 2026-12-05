# Null Lead Score Detection — Jul 14, 2026 Observation

## Symptom

During pipeline audit, a large number of leads show `lead_score IS NULL` despite having sources.

**Observed values for oliabo-fresno pipeline:**
- Total leads: 37,727
- Null scores: 6,228 (16.5% of pipeline)

## Detection Query

```sql
-- Count leads with null scores in a pipeline
SELECT COUNT(*) 
FROM people.pipelines pl
JOIN people.people p ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_fresno' 
  AND p.lead_score IS NULL;

-- Find source distribution for null-score leads
SELECT p.source, COUNT(*) as cnt
FROM people.pipelines pl
JOIN people.people p ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_fresno' 
  AND p.lead_score IS NULL
GROUP BY p.source
ORDER BY cnt DESC;
```

## Interpretation

Null scores indicate:
1. Leads that were recently added but not yet scored
2. Leads from sources that don't trigger automatic scoring
3. Leads affected by cross-city contamination (source mismatch)

## Recovery

Include null score count in cycle reports for alerting:
- `null_scores` in report structure
- Flag if null_scores > 10% of pipeline
- Escalate to orchestrator for scoring policy review