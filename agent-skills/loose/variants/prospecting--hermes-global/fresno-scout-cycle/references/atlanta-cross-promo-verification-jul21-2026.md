# Atlanta Scout Verification Pattern - Jul 21, 2026

## Atlanta Pipeline Contamination Check

```sql
-- Total Atlanta pipeline
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta';
-- Expected: 100

-- GA leads in Atlanta pipeline
SELECT COUNT(*) FROM people.pipelines pl JOIN people.people p ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_atlanta' AND UPPER(p.state) = 'GA';
-- Expected: 0 (contamination or empty)

-- CA contamination in Atlanta pipeline  
SELECT COUNT(*) FROM people.pipelines pl JOIN people.people p ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_atlanta' AND UPPER(p.state) = 'CA';
-- Expected: 100 (fully contaminated)
```

## Ecosystem Central GA Wellness/MLM Query

```sql
-- Total GA wellness/MLM leads
SELECT COUNT(*) FROM lead_scraper.oliabo_leads
WHERE UPPER(location_state) = 'GA'
AND (notes ILIKE '%wellness%' OR notes ILIKE '%fitness%' OR notes ILIKE '%health%'
     OR notes ILIKE '%nutrition%' OR notes ILIKE '%arbonne%' OR notes ILIKE '%norwex%'
     OR notes ILIKE '%scentsy%' OR notes ILIKE '%mlm%' OR notes ILIKE '%network%');

-- GA wellness/MLM with valid emails (exclude placeholders)
SELECT COUNT(*) FROM lead_scraper.oliabo_leads
WHERE UPPER(location_state) = 'GA' AND email IS NOT NULL AND email != '' AND email != 'email_needed'
AND (notes ILIKE '%wellness%' OR notes ILIKE '%fitness%' OR notes ILIKE '%health%'
     OR notes ILIKE '%nutrition%' OR notes ILIKE '%arbonne%' OR notes ILIKE '%norwex%'
     OR notes ILIKE '%scentsy%' OR notes ILIKE '%mlm%' OR notes ILIKE '%network%');
```

## GA Contamination in oliabo-fresno Pipeline (Jul 25, 2026)

When GA contamination exists in the Fresno pipeline, check occupation:

```sql
-- GA contamination in Fresno pipeline with occupation
SELECT p.first_name, p.last_name, p.city, p.state, p.occupation 
FROM people.pipelines pl JOIN people.people p ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) = 'GA';
```

**Jul 25, 2026 Finding:**
- 1 GA record in oliabo-fresno pipeline
- Kasey Swafford-Forrest, Registered Nurse, Clovis, GA
- **NOT actionable for cross-promo** - healthcare occupation ≠ wellness/MLM

## Jul 21-25, 2026 Verified Results

### Atlanta Pipeline
- **GA leads:** 0
- **CA contamination:** 100 (100%)

### GA Backup Leads (ecosystem_central)
- **GA wellness/MLM total:** 1,685 (updated Jul 25)
- **GA wellness/MLM with emails:** 857 (55% coverage)

### Cross-Promo Decision Matrix
| Scout | GA/TN/IL Leads | State | Email Coverage | Action |\n|-------|----------------|-------|--------------|--------|\n| Atlanta | 0 | GA | N/A | ❌ BLOCKED - same-day competitor + 0 GA leads |\n| Nashville | 0 | TN | N/A | ❌ BLOCKED - 0 TN leads in oliabo-nashville |\n| Chicago | 0 | IL | N/A | ❌ BLOCKED - 0 IL leads + historical June event |\n\n**Cross-promo viable:** FALSE (all cross-city scouts offline for target states)

## Same-Day Competitor Event Check

```sql
-- Check for Aug 15 events across all cities
SELECT event_name, event_date, city, state, venue FROM people.events WHERE event_date = '2026-08-15';
-- Atlanta event: Women's Wellness & Wealth Expo & Retreat - BLOCKS cross-promo
```