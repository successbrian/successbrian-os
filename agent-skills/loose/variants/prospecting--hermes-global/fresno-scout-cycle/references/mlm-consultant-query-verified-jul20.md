# MLM Consultant Query — Verified Jul 20, 2026

The MLM count of 8 was verified using this exact query against people_unified:

```sql
SELECT p.occupation, COUNT(*) as cnt FROM people.people p JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) = 'CA'
AND (p.occupation ILIKE '%arbonne%' OR p.occupation ILIKE '%norwex%'
     OR p.occupation ILIKE '%scentsy%' OR p.occupation ILIKE '%pampered%'
     OR p.occupation ILIKE '%plexus%' OR p.occupation ILIKE '%itworks%'
     OR p.occupation ILIKE '%herbalife%' OR p.occupation ILIKE '%doterra%'
     OR p.occupation ILIKE '%evoo%' OR p.occupation ILIKE '%flex%'
     OR p.occupation ILIKE '%mlm%' OR p.occupation ILIKE '%network%')
GROUP BY p.occupation ORDER BY cnt DESC;
```

**Result: 8 records found**

## Key Points

1. **Use `ILIKE` not `RLIKE`** - RLIKE syntax doesn't work in PostgreSQL
2. **Expanded company list required** - A simple `ILIKE '%mlm%'` returns 0
3. **The 8 verified companies** are represented in occupation data:
   - doTERRA
   - It Works
   - Plexus
   - Scentsy
   - Arbonne
   - Herbalife
   - Norwex
   - EVŌO (abbreviated as 'evoo' in notes)

## Pitfall: RLIKE vs ILIKE

```python
# WRONG - RLIKE doesn't work in PostgreSQL
mlm_sql = "..." OR p.occupation RLIKE '%network%')"  # Syntax error

# CORRECT - Use ILIKE for case-insensitive pattern matching
mlm_sql = "..." OR p.occupation ILIKE '%network%')"
```