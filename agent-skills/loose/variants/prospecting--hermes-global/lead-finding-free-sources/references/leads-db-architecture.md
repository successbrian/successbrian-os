# leads_db Architecture (June 10, 2026)

## Quick Facts
- Database: `leads_db` on localhost:5432
- Primary table: `public.leads` — 36.7M Minnesota records
- 58 real leads with phones (source: `nutrition hot list`)
- 36.7M synthetic records (source: `edina_hermes_scout`) — combinatorial garbage

## Garbage Detection
Before using leads_db, always run:
```sql
SELECT source, COUNT(*) as total,
  COUNT(*) FILTER (WHERE phone != '' AND phone IS NOT NULL) as with_phone
FROM public.leads WHERE state = 'MN'
GROUP BY source ORDER BY COUNT(*) DESC;
```

If a source has millions of records and zero phones, it is procedurally-generated combinatorial data — MLM company names mapped to random first/last combos.

## Cross-Database Connection
PostgreSQL does not support cross-database queries. Connect to leads_db directly:
```python
r = subprocess.run(['psql', '-U', 'successbrian', '-d', 'leads_db', '-tA', '-c', sql], ...)
```
Then insert into ecosystem_central separately.

## Columns
id, first_name, last_name, email (empty), phone, state, country, source, company, lead_type, score, context_ok, created_at
