# Fresno Scout Cycle Verification Patterns - July 21, 2026

## PostgreSQL Query Patterns

### Primary Pipeline Metrics
```sql
-- Total Fresno leads
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno';

-- CA leads  
SELECT COUNT(*) FROM people.pipelines pl JOIN people.people p ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) = 'CA';

-- Out-of-state leads
SELECT COUNT(*) FROM people.pipelines pl JOIN people.people p ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno' AND p.state IS NOT NULL AND UPPER(p.state) NOT IN ('CA');

-- OOS breakdown by state
SELECT p.state, COUNT(*) as cnt FROM people.pipelines pl JOIN people.people p ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno' AND p.state IS NOT NULL AND UPPER(p.state) NOT IN ('CA') GROUP BY p.state ORDER BY cnt DESC;
```

### Wellness/MLM Leads
```sql
-- Expanded wellness (includes massage/acupuncture) - returns 1,784
SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) = 'CA' AND (p.occupation ILIKE '%wellness%' OR p.occupation ILIKE '%fitness%' OR p.occupation ILIKE '%health%' OR p.occupation ILIKE '%nutrition%' OR p.occupation ILIKE '%massage%' OR p.occupation ILIKE '%acupunct%');

-- MLM consultants - returns 17
SELECT COUNT(*) FROM people.pipelines pl JOIN people.people p ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno' AND (p.occupation ILIKE '%mlm%' OR p.occupation ILIKE '%consultant%' OR p.occupation ILIKE '%distributor%');
```

### High-Score Prospects
```sql
-- Lead score >= 50 - returns 67,654 (verified)
SELECT COUNT(*) FROM people.pipelines pl JOIN people.people p ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_fresno' AND p.lead_score >= 50;
```

### Cross-City Scout Pipelines
```sql
-- Nashville pipeline (all CA-contaminated)
SELECT p.state, COUNT(*) FROM people.pipelines pl JOIN people.people p ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_nashville' GROUP BY p.state;

-- Atlanta pipeline (all CA-contaminated)
SELECT p.state, COUNT(*) FROM people.pipelines pl JOIN people.people p ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_atlanta' GROUP BY p.state;

-- Chicago pipeline
SELECT p.state, COUNT(*) FROM people.pipelines pl JOIN people.people p ON p.id = pl.person_id WHERE pl.pipeline = 'oliabo_chicago' GROUP BY p.state;
```

### Event Intelligence
```sql
-- Aug 15 events (competitor check)
SELECT event_name, event_date, city, state, venue FROM people.events WHERE event_date = '2026-08-15';
```

### Ecosystem Central Queries
```sql
-- Fresno metro leads
SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE UPPER(location_state) = 'CA' AND (UPPER(location_city) IN ('FRESNO', 'CLOVIS', 'MADERA', 'VISALIA', 'TULARE', 'HANFORD'));

-- GA wellness/MLM backup pool
SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE UPPER(location_state) = 'GA' AND (notes ILIKE '%wellness%' OR notes ILIKE '%fitness%' OR notes ILIKE '%health%' OR notes ILIKE '%nutrition%' OR notes ILIKE '%arbonne%' OR notes ILIKE '%norwex%' OR notes ILIKE '%scentsy%' OR notes ILIKE '%mlm%');

-- TN wellness/MLM backup pool
SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE UPPER(location_state) = 'TN' AND (notes ILIKE '%wellness%' OR notes ILIKE '%fitness%' OR notes ILIKE '%health%' OR notes ILIKE '%nutrition%' OR notes ILIKE '%arbonne%' OR notes ILIKE '%norwex%' OR notes ILIKE '%scentsy%' OR notes ILIKE '%mlm%');
```