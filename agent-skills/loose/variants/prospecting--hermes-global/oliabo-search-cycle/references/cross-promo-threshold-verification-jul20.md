# Cross-City Contamination Threshold Verification Pattern — July 20, 2026

## Core Rule
Before initiating cross-promo actions to another city, verify contamination leads meet TWO thresholds:
1. **State threshold**: ≥10 leads from that state in the pipeline
2. **Occupation threshold**: Of those leads, ≥10 must be in target categories (wellness/fitness/health/nutrition/MLM)

## Atlanta Verification (Jul 20, 2026)
```sql
-- Step 1: Check state contamination
SELECT p.state, COUNT(*) as cnt 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
  AND p.state IS NOT NULL 
  AND UPPER(p.state) NOT IN ('CA')
GROUP BY p.state;

-- Result: GA has only 1 lead (below state threshold)

-- Step 2: Check occupation category (if state threshold met)
SELECT COUNT(*) 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
  AND UPPER(p.state) = 'GA'
  AND (p.occupation ILIKE '%wellness%' 
       OR p.occupation ILIKE '%fitness%' 
       OR p.occupation ILIKE '%health%' 
       OR p.occupation ILIKE '%nutrition%'
       OR p.occupation ILIKE '%mlm%');

-- Result: 0 GA wellness/MLM leads in Fresno pipeline
```

## Ecosystem Central GA Wellness Backup
When Atlanta scout is offline, check ecosystem_central for GA wellness leads that could enable cross-promo if scout activates:
```sql
-- ecosystem_central uses notes field for occupation data (no occupation column)
SELECT COUNT(*) 
FROM lead_scraper.oliabo_leads 
WHERE UPPER(location_state) = 'GA'
  AND (notes ILIKE '%wellness%' 
       OR notes ILIKE '%fitness%' 
       OR notes ILIKE '%health%' 
       OR notes ILIKE '%nutrition%'
       OR notes ILIKE '%arbonne%' 
       OR notes ILIKE '%norwex%' 
       OR notes ILIKE '%scentsy%' 
       OR notes ILIKE '%mlm%');

-- Result: 1,668 GA wellness/MLM records available (Atlanta: 592, Alpharetta: 177)
-- Verified Jul 20, 2026 - cities in mixed-case require no UPPER() transformation
```

## Decision Matrix
| Scout Status | State Threshold | Occupation Threshold | Aug 15 Event | Cross-Promo Verdict |
|--------------|-----------------|---------------------|--------------|---------------------|
| OFFLINE | < 10 | < 10 | Competitor | NOT VIABLE |
| OFFLINE | < 10 | < 10 | None | NOT VIABLE |
| Active | ≥ 10 | ≥ 10 | None | VIABLE |
| Active | ≥ 10 | < 10 | None/Competitor | NOT VIABLE |

## Atlanta Specific Findings (Jul 20, 2026)
- Scout status: OFFLINE (k11-alpha host)
- GA contamination in Fresno pipeline: 1 lead (Registered Nurse - non-target)
- GA wellness/MLM leads in ecosystem_central: 1,668 available (backup pool)
- GA wellness/MLM leads in oliabo_atlanta pipeline: 0
- Aug 15 event: Women's Wellness & Wealth Expo & Retreat (competitor)
- **Verdict**: NOT VIABLE — all conditions fail (scout offline + no GA leads + competitor event)

This pattern prevents wasted cross-promo effort on non-viable targets.