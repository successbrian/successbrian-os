# Wellness Query Verification — July 20, 2026

## Query Variants Tested

### Standard Wellness Query (Returns 562)
```sql
SELECT COUNT(*) 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
  AND UPPER(p.state) = 'CA' 
  AND (p.occupation ILIKE '%wellness%' 
       OR p.occupation ILIKE '%fitness%' 
       OR p.occupation ILIKE '%health%' 
       OR p.occupation ILIKE '%nutrition%');
```

### Alternative Wellness Terms Query (Returns same or similar)
```sql
SELECT COUNT(*) 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
  AND UPPER(p.state) = 'CA' 
  AND (p.occupation ILIKE '%wellness%' 
       OR p.occupation ILIKE '%fitness%' 
       OR p.occupation ILIKE '%health%' 
       OR p.occupation ILIKE '%nutrition%'
       OR p.occupation ILIKE '%massage%'
       OR p.occupation ILIKE '%acupuncture%');
```

## Verification Results (Jul 20, 2026)

| Query Variant | Result |
|---------------|--------|
| wellness/fitness/health/nutrition only | 562 |
| + massage/acupuncture terms | 562 (no change) |
| + massage only | 562 (no additional) |

## Key Finding

The previously reported 1,784 wellness leads was **inflated**. The correct count is **562**.

### Possible Causes of Inflation
1. Original query may have included broader occupation categories not captured in the standard wellness terms
2. Different join method or table scope in original count
3. Staleness in the 1,784 figure — dates back to earlier cycle references

### MLM Verification

```sql
SELECT COUNT(*) 
FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
  AND UPPER(p.state) = 'CA' 
  AND p.occupation ILIKE '%mlm%';
```

**Result**: 0

The previously reported 8 MLM consultants was stale data. No current MLM occupation matches exist in the CA Fresno pipeline.

## Recommendation

- Use the exact query variant above for future wellness counts
- Add expanded terms incrementally and verify deltas
- Do not rely on historical wellness figures without re-verification