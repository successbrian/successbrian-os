## GA Cross-Promo Query Pattern - Fresno Scout

### Query for Out-of-State Leads (Cross-Promotion Opportunity)

When querying for specific states (like GA) for cross-promotion to other city events:

```sql
-- GA leads for Atlanta cross-promotion
SELECT p.first_name, p.last_name, p.city, p.state, p.occupation, p.primary_email, p.phone
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) = 'GA';
```

### Key Points

1. **Field order matters for Python parsing**: The query returns fields in the order specified. If parsing with `line.split(",")` in Python, verify the field count matches expectations.

2. **Case sensitivity**: Use `UPPER(p.state)` to ensure case-insensitive matching.

3. **Cross-promo targeting**: 
   - GA leads → Atlanta Women's Wellness & Wealth Expo (Aug 15)
   - TN leads → Nashville potential (but scout not registered)
   - TX leads → Large contamination source (no event conflict)

### Verified Result (Jul 19, 2026)
- **1 GA lead found**: Kasey Swafford-Forrest, Clovis, GA - Registered Nurse
- This lead was confirmed present in the pipeline despite Python parsing showing null in initial query
- Atlanta scout (oliabo-atlanta) offline with 0 pipeline - missed opportunity

### Integration with Cycle Script

For reliable GA lead extraction in autonomous cycles, use explicit field count checks:

```python
ga_detail = query_db("""
    SELECT first_name, last_name, city, state, occupation 
    FROM people.people p 
    JOIN people.pipelines pl ON p.id = pl.person_id 
    WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) = 'GA'
""")
if ga_detail:
    for line in ga_detail.split("\n"):
        parts = line.split(",")
        if len(parts) >= 4:
            # Safe access to fields
            record = {"first_name": parts[0], "last_name": parts[1], "city": parts[2], "state": parts[3]}
```