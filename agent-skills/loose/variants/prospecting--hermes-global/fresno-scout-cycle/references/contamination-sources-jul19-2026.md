# Contamination Source Analysis - July 19, 2026

## Out-of-State Contamination Breakdown

All 428 out-of-state records were tagged with note "Fresno area lead - auto-routed", indicating automated misrouting during lead ingestion.

### By State

| State | Count | Likely Source |
|-------|-------|---------------|
| TX | 179 | Shares city names Fresno/Clovis |
| NM | 167 | Shares city names Fresno/Clovis |
| TN | 25 | Nashville/Tennessee contamination |
| FL | 15 | Florida records |
| OH | 13 | Ohio records |
| CO | 12 | Colorado records |
| IL | 7 | Likely Chicago NPI mislabel (see references/chicago-search-mislabel-jul15.md) |
| SD | 6 | South Dakota records |
| PA | 3 | Pennsylvania records |
| GA | 1 | Georgia (Clovis Registered Nurse) |

### Total Contamination Sources (Estimated)

| Source | Contamination Count | States |
|--------|---------------------|--------|
| irs990 | ~274 | TX, NM, OH, PA |
| thatsthem_relative | ~58 | NM, TX, OH |
| thatsthem_split | ~36 | NM, TX |
| msv_verified | ~24 | TN |
| npi sources | 33 | FL, CO, IL, SD |

## Remediation

Contamination records should be:
1. Removed from `oliabo_fresno` pipeline
2. Re-routed to correct city pipelines (e.g., GA to `oliabo-atlanta` if exists)
3. Or tagged with appropriate state filter