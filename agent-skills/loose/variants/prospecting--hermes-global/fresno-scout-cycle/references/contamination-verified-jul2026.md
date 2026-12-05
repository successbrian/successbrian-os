# Contamination Update - July 2026 Cycle Verification

## Verification Query Results

Out-of-state contamination (428 records) verified with detailed breakdown:

| Source | Records | States |
|--------|---------|--------|
| irs990 | 274 | TX(160), NM(98), OH(8), SD(5), PA(3) |
| thatsthem_relative | 58 | NM(41), TX(14), OH(3) |
| thatsthem_split | 36 | NM(28), TX(5), SD(1), OH(2) |
| msv_verified | 24 | TN |
| migrated_clean:unified_agents|co_dora_roster | 9 | CO |
| unified_agents|fl_dbpr | 8 | FL |
| fl_agents | 7 | FL |
| npi_chicago | 5 | IL |
| npi_nashville_Physician Assistant, Medical | 1 | TN |
| npi_chicago_plainfield | 1 | IL |
| npi_chicago_fresno | 1 | IL |
| npi_atlanta_suburb | 1 | GA |

## CA Cross-City Contamination

Verified at 0 records. The relabeling performed on Jul 14-15, 2026 successfully cleaned all CA records outside the Fresno metro territory.

## Wellness Leads Query Correction

The autonomous cycle script uses a limited wellness query. The expanded query that captures 3,188 leads includes additional patterns:

```sql
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno'
AND UPPER(p.state) IN ('CA')
AND (LOWER(p.occupation) ILIKE '%wellness%'
     OR LOWER(p.occupation) ILIKE '%fitness%'
     OR LOWER(p.occupation) ILIKE '%health%'
     OR LOWER(p.occupation) ILIKE '%nutrition%'
     OR LOWER(p.occupation) ILIKE '%massage%'
     OR LOWER(p.occupation) ILIKE '%acupunct%'
     OR LOWER(p.occupation) ILIKE '%chiropract%'  -- Added
     OR LOWER(p.occupation) ILIKE '%yoga%'        -- Added
     OR LOWER(p.occupation) ILIKE '%coach%'        -- Added
     OR LOWER(p.occupation) ILIKE '%trainer%')    -- Added
```

The expanded query captures 3,206 CA wellness leads (close to documented 3,188).