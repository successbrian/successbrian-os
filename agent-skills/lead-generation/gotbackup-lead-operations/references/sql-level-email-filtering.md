# SQL-Level Email Pre-Filtering (Cycle #1160+)

## Problem
The heartbeat cycle queries `ORDER BY id DESC LIMIT N` from each source, then filters
in Python via `is_bad_email()`. For sources with heavy free-email saturation (e.g.
`npi_fresno_metro`, `npi_atlanta`), ALL N records returned can be gmail/yahoo/hotmail
addresses — the Python filter rejects every single one, and the source produces **zero**
leads for that cycle despite having thousands of records in the DB.

## Solution
Push the free-email exclusion into the SQL WHERE clause so only non-free, professional
emails are returned. This dramatically increases the yield rate per source.

```python
# SQL-level free email filter — applied in the WHERE clause
SQL_FREE_EMAIL_FILTER = (
    " AND primary_email !~* "
    "'(gmail|yahoo|hotmail|aol|outlook|live|msn|icloud|me|mac|protonmail|inbox|gmx|"
    "comcast|verizon|earthlink|juno|bellsouth|sbcglobal|att)\\.com$'"
)

# Query:
where = (
    f"source = '{source}' "
    f"AND primary_email ~ '@' AND primary_email != '' "
    f"AND first_name IS NOT NULL AND last_name IS NOT NULL"
    f" AND length(first_name) > 1 AND length(last_name) > 1"
    f" AND first_name !~ '[0-9]' AND last_name !~ '[0-9]'"
    f" AND primary_email ~ '@.*\\..*'"
    + SQL_FREE_EMAIL_FILTER
    + f" {not_in_clause}"
)
```

## Results (Cycle #1160 live DB query)
Pre-filtering changed `cslb_contractors` from 0 leads (all 30 SQL results were free-email
records rejected by Python) to 3 clean contractor leads in one cycle. Same pattern for
`lslbc_la_contractors` and `npi_atlanta`.

## Combined with Python-level filtering
The SQL filter is a **pre-filter**, not a replacement for `is_bad_email()`. The Python
function still catches:
- Junk domains (chase.com, ssfcu.org, akingump.com — employer join errors)
- Role accounts (info@, sales@, admin@)
- Government subdomains (*.gov, *.k12.*.us)
- .app TLDs, .local, malformed TLDs

## LIMIT optimization
With SQL-level filtering, increase `LIMIT` from 30 to 100. Previously 30 was sufficient
because Python was doing the heavy filtering; now SQL returns only viable candidates,
so a wider LIMIT ensures each source produces its PER_SOURCE_CAP allocation.

## Quick diagnostic
Run this SQL to check which sources have fresh non-free prospects before each cycle:
```sql
SELECT source, COUNT(*) AS fresh_nonfree
FROM people.people p
WHERE p.primary_email ~ '@'
  AND p.first_name IS NOT NULL AND p.last_name IS NOT NULL
  AND p.id NOT IN (SELECT unnest(ARRAY[...deployed_ids...]::bigint[]))
  AND p.primary_email !~* '(gmail|yahoo|hotmail|aol|outlook|live|msn|icloud|me|mac|protonmail)\.com$'
  AND p.primary_email !~ '@.*\.(gov|k12)'
GROUP BY source
ORDER BY fresh_nonfree DESC;
```
