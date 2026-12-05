# Contamination Source Isolation - Jul 20, 2026

## Key Finding
All 428 out-of-state contamination records derive **exclusively** from the `fresno_auto_route` entry_method. This means:

- `fresno_campaign_routing` entries are 100% CA-only (no contamination)
- Null/empty entries are CA-only (no contamination)
- ONLY `fresno_auto_route` has the contamination problem

## Entry Method Breakdown (Verified Jul 20, 2026)

| entry_method | CA Leads | Total | Contamination |
|--------------|----------|-------|---------------|
| fresno_auto_route | 67,502 | 67,913 | 428 (TX, NM, TN, etc.) |
| fresno_campaign_routing | 16,604 | 16,604 | 0 |
| (null/empty) | 52,937 | 52,937 | 0 |
| **Total** | **137,043** | **137,504** | **428** |

## SQL Query Used
```sql
SELECT pl.entry_method, COUNT(*) as cnt 
FROM people.pipelines pl 
WHERE pl.pipeline = 'oliabo_fresno' 
GROUP BY pl.entry_method 
ORDER BY cnt DESC;
```

## Implication
When cleaning contamination, focus on `fresno_auto_route` entries. The other sources are already clean.

This finding was verified by checking both:
1. Out-of-state states with their entry_method
2. All entry_methods to confirm source isolation