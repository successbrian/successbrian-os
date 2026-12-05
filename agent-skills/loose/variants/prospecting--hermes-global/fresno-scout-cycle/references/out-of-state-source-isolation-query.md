# Out-of-State Source Isolation Query

## Query: Verify Contamination Source

When contamination is detected, always check which entry_method is responsible:

```sql
-- Out-of-state contamination by entry_method
SELECT pl.entry_method, COUNT(*) as cnt 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
  AND p.state IS NOT NULL 
  AND UPPER(p.state) NOT IN ('CA')
GROUP BY pl.entry_method 
ORDER BY cnt DESC;
```

## Query: Entry Method Overview

```sql
-- All entry methods and their CA vs total counts
SELECT pl.entry_method, 
       SUM(CASE WHEN UPPER(p.state) = 'CA' THEN 1 ELSE 0 END) as ca_leads,
       COUNT(*) as total_leads
FROM people.pipelines pl 
LEFT JOIN people.people p ON pl.person_id = p.id 
WHERE pl.pipeline = 'oliabo_fresno' 
GROUP BY pl.entry_method 
ORDER BY cnt DESC;
```

## Verified Result (Jul 20, 2026)

| entry_method | CA Leads | Total | Contamination |
|--------------|----------|-------|---------------|
| fresno_auto_route | 67,502 | 67,913 | 428 |
| fresno_campaign_routing | 16,604 | 16,604 | 0 |
| (null/empty) | 52,937 | 52,937 | 0 |

**Critical insight:** Contamination is isolated to a single source. Only `fresno_auto_route` requires cleanup intervention.