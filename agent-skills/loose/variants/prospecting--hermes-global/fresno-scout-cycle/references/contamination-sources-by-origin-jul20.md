# Out-of-State Contamination Sources — Fresno Pipeline (Jul 20, 2026)

When querying contamination sources for the Fresno scout, use this query to identify cross-contamination origins:

```sql
SELECT p.source, COUNT(*) as cnt 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) NOT IN ('CA')
GROUP BY p.source 
ORDER BY cnt DESC
```

## Verified Contamination Breakdown (Jul 20, 2026)

| Source | Count | Notes |
|--------|-------|-------|
| irs990 | 274 | IRS filings - national scope |
| thatsthem_relative | 58 | Relative search - can cross state lines |
| thatsthem_split | 36 | Split detection - cross-state capture |
| msv_verified | 24 | MSV verification - needs CA filter |
| migrated_clean:unified_agents|co_dora_roster | 9 | CO DORA migration artifact |
| unified_agents|fl_dbpr | 8 | FL DBPR - Florida contamination |
| fl_agents | 7 | FL-specific agents |
| npi_chicago | 5 | Chicago NPI data - cross-pollution from Chicago scout |
| npi_nashville_Physician Assistant, Medical | 1 | Nashville NPI cross-contamination |
| npi_chicago_plainfield | 1 | Plainfield-specific |
| npi_atlanta_suburb | 1 | Atlanta suburb - competitor territory |

## Remediation Priority

1. **High:** npi_chicago (5), npi_nashville, npi_atlanta - cross-scout contamination. These should be quarantined or reassigned.
2. **Medium:** irs990, thatsthem* sources - add state validation during ingestion.
3. **Low:** msv_verified, migrated_clean sources - audit for CA-only filter compliance.

## Session Query Pattern

For contamination detection from CLI:
```bash
psql -U successbrian -d people_unified -t -A -F ',' -c "SELECT p.source, COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) NOT IN ('CA') GROUP BY p.source ORDER BY 2 DESC"
```