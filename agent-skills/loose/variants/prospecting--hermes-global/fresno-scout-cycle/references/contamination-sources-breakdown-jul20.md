# Contamination Sources Breakdown (Jul 20, 2026)

## Out-of-State Distribution (428 total)

| State | Count | Primary Sources |
|-------|-------|-----------------|
| TX | 179 | irs990(160), thatsthem_relative(14), thatsthem_split(5) |
| NM | 167 | irs990(98), thatsthem_relative(41), thatsthem_split(28) |
| TN | 25 | msv_verified(24), npi_nashville_Physician Assistant(1) |
| FL | 15 | fl_agents(7), unified_agents|fl_dbpr(8) |
| OH | 13 | irs990(8), thatsthem_relative(3), thatsthem_split(2) |
| CO | 12 | unified_agents|co_dora_roster(9), co_dora_roster(3) |
| IL | 7 | npi_chicago(5), npi_chicago_fresno(1), irs990(1) |
| SD | 6 | irs990(5), unknown(1) |
| PA | 3 | irs990(3) |
| GA | 1 | npi_atlanta_suburb (Kasey Swafford-Forrest, Registered Nurse) |

## Contamination Sources Detail

### irs990 (Healthcare nonprofit database)
- National scope causes TX/NM/oh contamination
- Total Fresno contamination: 274 records
- Query: `source ILIKE '%irs990%'`

### thatsthem_relative / thatsthem_split
- Phone-verified leads with national spread
- NM-heavy contamination pattern
- Total Fresno contamination: 58 + 36 = 94 records

### msv_verified
- Lead source with TN concentration
- All 24 TN records are this source

### NPI Suburb Sources
- `npi_atlanta_suburb` — GA contamination (1 healthcare record)
- `npi_nashville_Physician Assistant` — TN contamination (1 healthcare record)
- These explain cross-state leakage; NOT wellness/MLM viable

## Cross-Promo Threshold Check
See `cross-promo-queries.md` for SQL patterns.

**Jul 20 Result:** No contaminated state has ≥10 wellness/MLM leads. Cross-promo not viable.