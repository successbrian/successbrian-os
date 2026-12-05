# Ecosystem Central Connection Pattern - Fresno Scout

## Working Connection (Verified Jul 20, 2026)
All database operations for Fresno prospecting use Unix socket connection:

```bash
psql -U successbrian -d ecosystem_central -t -A -F "," -c "SQL HERE"
```

## Column Reference for oliabo_leads

| Column | Type | Notes |
|--------|------|-------|
| city | text | Primary geo-filter field - use UPPER(city) for consistency |
| full_name | text | Person name |
| email | text | Mostly empty for NPI leads - only institutional emails found |
| phone | text | Extracted from NPI `telephone` JSON field |
| source | text | Source tag: 'npi_fresno_metro', 'fresno_search' |
| notes | text | Taxonomy type or notes from discovery |
| status | text | 'new' (default), 'pending', 'enriched' |
| quality_score | int | 40 for NPI providers |

## Pitfall - TCP Connection Failure
**Jul 20, 2026:** Attempting TCP connection (`127.0.0.1:5432`) with `memory_writer` role failed:
```
psql: error: connection to server at "127.0.0.1", port 5432 failed: FATAL: password authentication failed
```

**Solution:** Use Unix socket with `successbrian` role. TCP connections from cron mode are unreliable.