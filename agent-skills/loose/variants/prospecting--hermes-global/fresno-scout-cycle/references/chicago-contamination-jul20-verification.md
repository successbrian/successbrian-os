# Chicago Contamination Verification — July 20, 2026

## Illinois Contamination in oliabo_fresno Pipeline

**Finding:** 7 leads in Fresno pipeline with IL state, all from `fresno_auto_route` source.

### Sample Records
| First Name | Last Name | City | State | Occupation |
|------------|-----------|------|-------|------------|
| Simranpreet | Brar | Fresno | IL | Nurse Practitioner, Family |
| Panah | Nabili | Fresno | IL | Podiatrist, Foot & Ankle Surgery |
| Hilary | Allen | Clovis | IL | Dentist |
| Nikhilesh | Choudhary | Clovis | IL | Dentist |

**Interpretation:** These are geographic mislabelings — records with city names of "Fresno" or "Clovis" but state = 'IL'. They represent data quality issues in the auto-routing source, not actual Chicago/GA contamination.

## Georgia Contamination in oliabo_fresno Pipeline

**Finding:** 1 lead in Fresno pipeline with GA state.

### Record
| First Name | Last Name | City | State | Occupation |
|------------|-----------|------|-------|------------|
| Kasey | Swafford-Forrest | Clovis | GA | Registered Nurse |

**Interpretation:** Not a wellness/fitness/MLM lead. Cross-promo threshold requires ≥10 wellness/MLM leads in target state.

## Cross-Promo Viability Verdict

| Scout | Aug 15 Event | Contamination Count | Wellness/MLM Count | Verdict |
|-------|--------------|---------------------|-------------------|---------|
| Chicago | None (Jun 24 past) | 7 (mislabel) | 0 | NOT VIABLE |
| Atlanta | Women's Wellness & Wealth Expo (competitor) | 1 (RN, not wellness) | 0 | NOT VIABLE |
| Nashville | None (Jun 26 Brentwood) | 0 | 0 | NOT VIABLE |

**Key:** Atlanta has a SAME-DAY competitor event (Women's Wellness & Wealth Expo & Retreat), AND zero wellness/MLM contamination.

## Query Pattern for Contamination Analysis

```sql
-- Check contamination by state with record samples
SELECT p.state, COUNT(*) as cnt
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' 
  AND p.state IS NOT NULL 
  AND UPPER(p.state) NOT IN ('CA')
GROUP BY p.state
ORDER BY cnt DESC;

-- Sample contamination records for occupation analysis
SELECT p.first_name, p.last_name, p.city, p.state, p.occupation
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' 
  AND UPPER(p.state) = 'GA';
```

## ecosystem_central Fresno Metro Query Pattern

```sql
-- Fresno metro leads (correct column names: location_city, location_state)
SELECT COUNT(*) as total,
       COUNT(*) FILTER (WHERE email IS NOT NULL AND email != '') as with_email,
       COUNT(*) FILTER (WHERE phone IS NOT NULL AND phone != '') as with_phone
FROM lead_scraper.oliabo_leads
WHERE UPPER(location_city) IN ('FRESNO','CLOVIS','MADERA','VISALIA','TULARE','HANFORD')
  AND UPPER(location_state) = 'CA';
```

**Verified Jul 20, 2026:** 392 total leads, 2 with email, 390 with phone — phone-only enrichment priority.