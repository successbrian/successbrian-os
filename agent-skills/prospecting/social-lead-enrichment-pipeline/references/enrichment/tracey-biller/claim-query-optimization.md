# MSV Scraper Claim Query — Optimization (Jun 13 2026)

## The Problem

The `_claim_records` function in `msv_scraper.py` used a correlated subquery to get each person's phone number:

```sql
SELECT (SELECT phone FROM people.phones ph WHERE ph.person_id = p.id LIMIT 1) as phone
FROM people.people p
```

On a 1.77M-row `people.people` table with 2.6M rows in `people.phones`, this ran for each candidate row in the WHERE clause — effectively a nested loop join with no index benefit. Result: queries timed out at 30s+.

## The Fix

Replace the correlated subquery with a CTE using `DISTINCT ON` + LEFT JOIN:

```sql
WITH phone_map AS (
    SELECT DISTINCT ON (person_id) person_id, phone 
    FROM people.phones 
    WHERE phone IS NOT NULL AND phone != ''
),
claimed AS (
    SELECT p.id, p.first_name, p.last_name, p.city, p.state, p.extra_data,
           pm.phone
    FROM people.people p
    LEFT JOIN phone_map pm ON pm.person_id = p.id
    WHERE msv_date IS NULL
      AND primary_email IS NULL
      ...
)
```

## Result

Claim query completes in <100ms. The CTE is evaluated once (aggregating the phones table into one row per person), then joined — no per-row execution.

## Canonical Pattern

Any claim query on `people.people` that needs data from a related table (phones, emails, social_profiles) should use this pattern:
1. CTE with `DISTINCT ON (fk_column)` for each related table
2. LEFT JOIN the CTEs in the main query
3. Never use correlated subqueries in the SELECT clause on large tables
