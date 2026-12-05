# Out-of-State Contamination — July 19, 2026

## Summary
**Total: 428 out-of-state contamination records** in the oliabo_fresno pipeline.

## Definition
Records where `LOWER(city)` matches Fresno metro cities but `state != 'CA'`. This occurs when national data sources (irs990, msv_verified, thatsthem_*) place "Fresno", "Clovis", etc. in other states.

## Contamination by Source

| Source | Records | States |
|--------|---------|--------|
| irs990 | 274 | TX(160), NM(98), OH(8), SD(5), PA(3) |
| thatsthem_relative | 58 | NM(41), TX(14), OH(3) |
| thatsthem_split | 36 | NM(28), TX(5) |
| msv_verified | 24 | TN |
| migrated_clean:unified_agents\|co_dora_roster | 9 | CO |
| unified_agents\|fl_dbpr | 8 | FL |
| fl_agents | 7 | FL |
| npi_chicago | 5 | IL |
| npi_chicago_plainfield | 1 | IL |
| **npi_nashville_Physician Assistant, Medical | 1 | TN** |
| npi_chicago_fresno | 1 | IL |
| npi_atlanta_suburb | 1 | GA |

## Query Pattern

```sql
SELECT p.source, p.state, COUNT(*) as cnt 
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
AND LOWER(p.city) IN ('fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford')
AND p.state != 'CA'
GROUP BY p.source, p.state
ORDER BY cnt DESC;
```

## Note on msv_verified
Documented contamination in skill showed TX(179)/NM(167), but actual query results show only TN(24). The msv_verified source has 67,552 CA records + 24 TN + 26 null-state records. Contamination is lower than originally documented.

## Cross-City Opportunity
- **oliabo-atlanta**: OFFLINE (role: atlanta-scout)
- Atlanta pipeline has 0 leads
- Only 1 GA record in Fresno pipeline (Clovis, Registered Nurse, no email)
- Strategic cross-promotion opportunity exists for GA wellness prospects to attend Dream Big Fresno vs the same-day competitor event (Women's Wellness & Wealth Expo, Aug 15)