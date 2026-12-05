# Cross-City Contamination Source Queries (Jul 20, 2026)

## Query: Contamination by Source and State
```sql
SELECT p.state, p.source, COUNT(*) as cnt 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
  AND p.state IS NOT NULL 
  AND UPPER(p.state) NOT IN ('CA')
GROUP BY p.state, p.source 
ORDER BY cnt DESC;
```

## Query: Contamination Wellness/MLM Check for Specific State
```sql
SELECT p.state, COUNT(*) 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
  AND UPPER(p.state) = 'GA'
  AND (
    p.occupation ILIKE '%wellness%' OR 
    p.occupation ILIKE '%fitness%' OR 
    p.occupation ILIKE '%mlm%' OR 
    p.occupation ILIKE '%health%' OR 
    p.occupation ILIKE '%nutrition%'
  );
```

## Query: Nashville Event Check (Cross-City Intel)
```sql
SELECT event_name, event_date, city, state 
FROM people.events 
WHERE (city ILIKE '%nashville%' OR state = 'TN') 
  AND event_date = '2026-08-15';
```

## Query: Sister Scout Pipeline Status
```sql
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_nashville';
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta';
```

## Key Insight
When checking sister scout status for cross-promo viability:
1. Query their pipeline count
2. Check for ANY wellness/MLM leads in contaminated records from that state
3. If <10 wellness/MLM leads with low/no email coverage → skip cross-promo action

## Jul 20, 2026 Verified Results
**GA wellness/MLM query returned: 0 records**
- Contamination in GA: 1 record total (non-wellness/MLM)
- Atlanta scout: OFFLINE on hub
- **CROSS-PROMO THRESHOLD NOT MET** — skip activation