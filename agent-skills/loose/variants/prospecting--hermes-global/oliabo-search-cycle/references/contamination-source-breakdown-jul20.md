# Contamination Source Breakdown — Verified Jul 20, 2026

## Query Pattern
```sql
SELECT p.source, COUNT(*) as cnt
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) NOT IN ('CA')
GROUP BY p.source
ORDER BY cnt DESC;
```

## Verified Results (Jul 20, 2026)

| Source | Count | Remediation Priority |
|--------|-------|---------------------|
| irs990 | 274 | Medium - national scope filing data |
| thatsthem_relative | 58 | Medium - relative search crosses state lines |
| thatsthem_split | 36 | Medium - split detection cross-state capture |
| msv_verified | 24 | Low - needs CA filter |
| migrated_clean:unified_agents|co_dora_roster | 12 | Low - migration artifact |
| unified_agents|fl_dbpr | 8 | Low - Florida contamination |
| fl_agents | 7 | Low - FL-specific |
| npi_chicago | 5 | **High** - cross-scout contamination |
| npi_nashville_Physician Assistant, Medical | 1 | **High** - cross-scout contamination |
| npi_atlanta_suburb | 1 | **High** - competitor territory |

## Cross-Scout Contamination Detection

When multiple scouts operate on shared data, contamination appears in source column:
- `npi_chicago` - 5 leads from Chicago scout in Fresno pipeline
- `npi_nashville_Physician Assistant` - 1 lead from Nashville scout
- `npi_atlanta_suburb` - 1 lead from Atlanta scout

**Total cross-scout contamination: 7 leads** - quarantine or reassign to correct scout.

## Usage
Run before cycle report to identify remediation priorities. Sources with HIGH priority should be quarantined to prevent further cross-contamination.