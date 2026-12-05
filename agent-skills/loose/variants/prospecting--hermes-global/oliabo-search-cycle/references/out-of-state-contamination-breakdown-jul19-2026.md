# Out-of-State Contamination Breakdown (July 19, 2026)

## Summary

Total out-of-state contamination in `oliabo_fresno` pipeline: **428 records**

All contamination records were tagged with note "Fresno area lead - auto-routed", indicating automated misrouting during lead ingestion.

## By State (Verified Jul 19, 2026)

| State | Count | Likely Source |
|-------|-------|---------------|
| TX | 179 | Shares city names (Fresno, Clovis) |
| NM | 167 | Shares city names (Fresno, Clovis) |
| TN | 25 | Nashville/Tennessee contamination |
| FL | 15 | Florida records |
| OH | 13 | Ohio records |
| CO | 12 | Colorado records |
| IL | 7 | Chicago NPI mislabel |
| SD | 6 | South Dakota records |
| PA | 3 | Pennsylvania records |
| GA | 1 | Georgia (Clovis Registered Nurse) |

## Contamination Sources

| Source | Contamination Count | States |
|--------|---------------------|--------|
| irs990 | ~274 | TX, NM, OH, PA |
| thatsthem_relative | ~58 | NM, TX, OH |
| thatsthem_split | ~36 | NM, TX |
| msv_verified | ~24 | TN |
| npi sources | 33 | FL, CO, IL, SD |

## Cross-Promo Threshold (Jul 19, 2026)

When evaluating cross-promo opportunity with Atlanta (same-day competitor, Aug 15):
**GA contamination count: 1** - NOT viable for cross-promo because:
1. Occupation is healthcare-focused (Registered Nurse), not wellness/MLM
2. Only 1 record falls below threshold (< 10 wellness/fitness/MLM leads)

**Rule:** Only cross-promo when contaminated state has ≥10 wellness/MLM leads with ≥50% email coverage.

## Remediation

Contamination records should be:
1. Removed from `oliabo_fresno` pipeline
2. Re-routed to correct city pipelines
3. Or tagged with appropriate state filter