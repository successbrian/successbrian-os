# Email Verification Pattern Fix - Jul 20, 2026

## Issue
The `~ '@'` regex pattern in PostgreSQL was returning false negatives for email verification queries, while `LIKE '%@%'` correctly identified verified email addresses.

## Investigation
Tested both patterns on `people_unified` database:

```sql
-- Postgres regex pattern (returns 0 - INCORRECT)
SELECT COUNT(*) FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) = 'CA' 
AND primary_email ~ '@%'

-- SQL LIKE pattern (returns 75,581 - CORRECT)  
SELECT COUNT(*) FROM people.pipelines pl JOIN people.people p ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) = 'CA' 
AND primary_email LIKE '%@%'
```

## Root Cause
The PostgreSQL regex pattern `~ '@%'` was malformed. For simple "contains @" matching, `LIKE '%@%'` is more reliable and clearer.

## Verified Count
**75,581** CA leads with verified email addresses (using LIKE pattern).

## Sample Verified Emails from Fresno Pipeline
- jah@gmail.com (gmail.com)
- 018jah@gmail.com
- 08mps3@gmail.com
- jane.johnson@halo.com (personal domain)
- jah.harmon8@aol.com (aol.com)

These are personal email addresses, not institutional ones like the ecosystem_central emails.