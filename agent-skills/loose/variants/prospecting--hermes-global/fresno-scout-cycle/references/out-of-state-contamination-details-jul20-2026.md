# Out-of-State Contamination Query - July 20, 2026

## Verified Query Pattern (Fixes column ambiguity)
When joining `people.people` and `people.pipelines`, both tables have a `state` column. Must qualify with table alias.

```sql
SELECT p.state, COUNT(*) 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
  AND p.state IS NOT NULL 
  AND UPPER(p.state) NOT IN ('CA')
GROUP BY p.state
ORDER BY COUNT(*) DESC;
```

## Verified Results
| State | Count |
|-------|-------|
| TX | 179 |
| NM | 167 |
| TN | 25 |
| FL | 15 |
| OH | 13 |
| CO | 12 |
| IL | 7 |
| SD | 6 |
| PA | 3 |
| GA | 1 |

**Total:** 428 out-of-state leads

## Source-Level Breakdown
| Source | Records | States |
|--------|---------|--------|
| migrated_clean:unified_agents|co_dora_roster | 9 | CO |
| unified_agents|fl_dbpr | 8 | FL |
| fl_agents | 7 | FL |
| npi_chicago_plainfield | 1 | IL |
| npi_atlanta_suburb | 1 | GA |

See `references/ga-cross-promo-verification-jul20-2026.md` for GA-specific cross-promo analysis.