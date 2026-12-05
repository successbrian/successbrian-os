# Cross-City Pollution Verification - Jul 20, 2026

## Verification Protocol

When checking cross-city contamination for a scout, use this exact query pattern:

```sql
-- Check for contaminated state X in scout pipeline Y
SELECT p.state, COUNT(*) 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = '{target_pipeline}' 
  AND p.state IS NOT NULL 
  AND UPPER(p.state) NOT IN ('{primary_state}')
GROUP BY p.state 
ORDER BY COUNT(*) DESC;
```

## Jul 20, 2026 Findings

### Fresno Pipeline Contamination
| State | Count | Notes |
|-------|-------|-------|
| TX | 179 | Auto-route leakage |
| NM | 167 | Auto-route leakage |
| TN | 25 | Auto-route leakage |
| FL | 15 | Auto-route leakage |
| OH | 13 | Auto-route leakage |
| CO | 12 | Auto-route leakage |
| IL | 7 | Geographic mislabelings (Dentist/Clovis/IL, Nurse/Fresno/IL) |
| SD | 6 | Auto-route leakage |
| PA | 3 | Auto-route leakage |
| GA | 1 | Registered Nurse (non-wellness/MLM) |

**Source**: 100% from `fresno_auto_route` entry method

### Cross-Promo Threshold Check
For cross-promo viability, verify BOTH:
1. **State contamination ≥ 10 leads**
2. **Occupation match in wellness/MLM categories**

**Example: Atlanta GA check**
```sql
-- GA leads in Fresno pipeline
SELECT COUNT(*) FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) = 'GA';
-- Result: 1 (below threshold)

-- But ecosystem_central GA wellness/MLM (for intel if Atlanta comes online)
SELECT COUNT(*) FROM lead_scraper.oliabo_leads
WHERE UPPER(location_state) = 'GA'
  AND (notes ILIKE '%wellness%' OR notes ILIKE '%fitness%' OR notes ILIKE '%health%'
       OR notes ILIKE '%nutrition%' OR notes ILIKE '%arbonne%' OR notes ILIKE '%norwex%'
       OR notes ILIKE '%scentsy%' OR notes ILIKE '%mlm%' OR notes ILIKE '%network%');
-- Result: 1,663 (available for intel)
```

**VERDICT**: Atlanta cross-promo NOT viable (1 GA lead in Fresno pipeline, scout OFFLINE, competitor event same day Aug 15)

### Event Cross-Verification (Aug 15, 2026)
```sql
SELECT event_name, city, state, venue 
FROM people.events 
WHERE event_date = '2026-08-15'::date;
```

Results:
- Dream Big Fresno (Fresno, CA) — Primary target
- Women's Wellness & Wealth Expo & Retreat (Atlanta, GA) — Competitor (same day)

No August 15 events in Chicago, Nashville, or other scout cities.