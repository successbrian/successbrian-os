# Cross-City Contamination Patterns in Oliabo Scout Pipelines

## Observed Pattern (Jul 14, 2026)

Pipeline growth: 24,824 → 40,693 (+15,869) after NPI metro survey.
However, source breakdown revealed `chicago_search` contributing 5,089 leads to the Fresno pipeline.

### Detection Query

```sql
SELECT ppl.source, COUNT(*) as cnt
FROM people.pipelines pl
JOIN people.people ppl ON pl.person_id = ppl.id
WHERE pl.pipeline = 'oliabo_fresno'
GROUP BY ppl.source 
ORDER BY cnt DESC;
```

### Contamination Indicators

| Indicator | Finding |
|-----------|---------|
| Non-metro source in Fresno pipeline | `chicago_search` = 5,089 leads |
| Source prefix mismatch | Name suggests one city, belongs to another |
| Metro count shortfall | 40,693 total - 5,089 contamination = 35,604 true Fresno leads |

## Root Cause Analysis

1. **NPI API State-wide queries**: When querying `state=CA` without city restriction, results include entire state (including non-metro areas)

2. **Previous cycle cross-insert**: The `chicago_search` source suggests a prior run may have tagged Chicago leads with `pipeline='oliabo_fresno'`

3. **NPI suburb overlap**: `npi_visalia`, `npi_clovis` sources appear separately but may overlap with `npi_fresno`

## Cleanup Pattern

To identify and handle contaminated leads:

```sql
-- Find non-metro leads in pipeline
SELECT p.first_name, p.last_name, p.city, p.source
FROM people.pipelines pl
JOIN people.people p ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_fresno'
  AND (LOWER(p.city) NOT IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford')
       OR p.state != 'CA');

-- Correct source tagging
UPDATE people.people 
SET source = 'npi_' || LOWER(city), sources = '{npi_corrected}'
WHERE source = 'npi_hanford' AND city IN ('Fresno', 'Clovis', 'Madera');
```

## Prevention Checklist

1. Before NPI insert, verify city matches target metro list
2. After bulk insert, run source breakdown check
3. Cross-check non-target source counts (should be ~0)
4. Include city validation in INSERT values