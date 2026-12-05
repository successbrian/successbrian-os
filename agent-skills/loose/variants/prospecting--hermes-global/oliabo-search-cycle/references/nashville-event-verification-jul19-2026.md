## Nashville Scout Event Verification — July 19, 2026

### Key Finding
**Nashville/TN has NO events on August 15, 2026.** Verified via database query.

### Verification Queries

**Event check:**
```sql
SELECT event_name, event_date, city, state 
FROM people.events 
WHERE (city ILIKE '%nashville%' OR state = 'TN') 
  AND event_date = '2026-08-15';
-- Result: Empty (no events)
```

**Pipeline location audit:**
```sql
SELECT p.state, COUNT(*) 
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_nashville'
GROUP BY p.state;
-- Result: CA,735 (all records are CA, not TN/GA)
```

**Nashville wellness/MLM count:**
```sql
SELECT COUNT(*) 
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_nashville'
AND (p.occupation ILIKE '%wellness%' OR p.occupation ILIKE '%fitness%' 
     OR p.occupation ILIKE '%health%' OR p.occupation ILIKE '%nutrition%' 
     OR p.occupation ILIKE '%mlm%');
-- Result: 20 (all CA location, not TN/GA)
```

### Scout Status (Hub)
| Field | Value |
|-------|-------|
| Hub Status | offline |
| Host | k11-alpha |
| Role | city-scout |

### Conclusion
- No Nashville Aug 15 event to compete with
- Nashville pipeline is offline but contains only CA leads (misrouted)
- No cross-promo risk from Nashville market