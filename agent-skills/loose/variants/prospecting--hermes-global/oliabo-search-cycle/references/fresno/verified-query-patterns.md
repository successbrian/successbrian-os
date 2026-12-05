# Fresno Scout - Verified Query Patterns (Jul 14-15, 2026)

## Pipeline Queries

### Total Pipeline Count
```sql
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_fresno';
```

### Email Verified Count (Method 1 - via primary_email)
```sql
SELECT COUNT(*) FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
AND p.primary_email IS NOT NULL 
AND p.primary_email != '';
```

### Source Breakdown
```sql
SELECT source, COUNT(*) as cnt 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
GROUP BY source 
ORDER BY cnt DESC LIMIT 10;
```

### Wellness/MLM Leads (Comprehensive Query)
```sql
SELECT COUNT(*) FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
AND (p.occupation ILIKE '%wellness%' 
     OR p.occupation ILIKE '%mlm%' 
     OR p.occupation ILIKE '%network%' 
     OR p.occupation ILIKE '%fitness%' 
     OR p.occupation ILIKE '%nutritionist%' 
     OR p.occupation ILIKE '%health%' 
     OR p.occupation ILIKE '%yoga%' 
     OR p.occupation ILIKE '%herbalife%' 
     OR p.occupation ILIKE '%arbonne%' 
     OR p.occupation ILIKE '%scentsy%' 
     OR p.occupation ILIKE '%norwex%');
```

### Cross-City Event Check (Aug 15)
```sql
SELECT event_name, city, state, event_date, venue 
FROM people.events 
WHERE event_date = '2026-08-15';
```

## Results Verified (Jul 15, 2026)
- Total Pipeline: 59,082
- Email Verified: 1,499 
- Wellness/MLM: 774 (using comprehensive occupation matching)
- Aug 15 Events: 2 (Atlanta GA + Fresno CA competitor event)

## Results Verified (Jul 19, 2026)
- Total Pipeline: 111,225
- Email Verified: 57,027
- Wellness/MLM: 547
- Aug 15 Events: 2 (Women's Wellness & Wealth Expo - Atlanta, GA; Dream Big Fresno - Fresno, CA)
- Scraper leads (ecosystem_central): 678
- Source diversity: 2 (npi_fresno_metro, fresno_search)

## Results Verified (Jul 20, 2026 - Session Update)
- Total Pipeline: 117,598
- Email Verified: 57,027
- Wellness/Fitness/Health/Nutrition (CA): 1,784
- MLM Consultants (CA): 8
- Athletic Trainers + Health Coach: 5 verified leads with emails
- Out-of-state contamination: 428 (cross-promo targets)
- Source diversity: 9

See `references/fresno/lead-discovery-queries-verified.md` for complete query patterns with results.