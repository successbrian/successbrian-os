## Database Sequence Pitfall (NEW June 27, 2026)

The `people.people` table's `id` column has **no DEFAULT sequence value** and requires explicit sequence usage. After mass deletions, the sequence can drift below the max(id), causing insert failures.

**Solution:** Either use `NEXTVAL` explicitly or reset the sequence:

```sql
-- Reset sequence to max(id) + 1 before inserts
SELECT setval('people.people_id_seq', (SELECT MAX(id) FROM people.people) + 1, true);

-- Or use explicit NEXTVAL in each insert  
INSERT INTO people.people (id, first_name, last_name, source, tags, status) 
VALUES ((SELECT nextval('people.people_id_seq')), 'First', 'Last', 'gig-scout', ARRAY['gig_worker'], 'new');
```

**Pitfall discovered June 27, 2026:** The `RETURNING` clause in INSERT statements fails silently when the sequence isn't properly configured. When using `INSERT ... RETURNING id`, if the sequence has no default, PostgreSQL inserts successfully but `RETURNING id` returns empty/NULL because the id column was implicitly set to NULL and then the row was rejected. Always verify with a follow-up SELECT query or use explicit sequence values.