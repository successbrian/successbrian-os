# DSN search_path Pitfall — psycopg2 Does Not Accept search_path in DSN

## The Problem
psycopg2's `make_dsn()` function rejects `search_path` as an invalid connection option:
```
psycopg2.ProgrammingError: invalid dsn: invalid connection option "search_path"
```

## Affected Services (Sep 2026)
- `outreach-sender.service` (Oliabo Outreach Sender)
- Any enrichment pipeline service using psycopg2 with DSN containing `search_path`

## Root Cause
psycopg2 parses DSN strings with a strict set of recognized parameters. `search_path` is a PostgreSQL session variable, NOT a libpq connection parameter. It cannot be passed in the DSN string.

## Solution
**Set search_path at the database level** (one-time, persistent):
```bash
# Run as postgres superuser
sudo -u postgres psql -c "ALTER DATABASE ecosystem_central SET search_path = outreach,public;"
```

**Then use clean DSN without search_path:**
```ini
# Service file / environment
Environment="ECOSYSTEM_CENTRAL_DSN=host=localhost dbname=ecosystem_central user=successbrian password=postgres port=5432"
Environment="PEOPLE_UNIFIED_DSN=host=localhost dbname=people_unified user=successbrian password=postgres port=5432"
```

## Verification
```bash
# Test connection with clean DSN
python3 -c "import psycopg2; psycopg2.connect('host=localhost dbname=ecosystem_central user=successbrian password=postgres port=5432')"
# Should succeed

# Test with search_path in DSN (should fail)
python3 -c "import psycopg2; psycopg2.connect('host=localhost dbname=ecosystem_central user=successbrian password=postgres port=5432 search_path=outreach,public')"
# -> ProgrammingError: invalid dsn: invalid connection option "search_path"
```

## Session Reference
- **Date**: Sep 13 2026
- **Service Fixed**: outreach-sender.service (Oliabo Outreach Sender)
- **Error**: `psycopg2.ProgrammingError: invalid dsn: invalid connection option "search_path"` at `track_conn()` line 139
- **Fix Applied**: Removed `search_path=outreach,public` from `ECOSYSTEM_CENTRAL_DSN`; ran `ALTER DATABASE ecosystem_central SET search_path = outreach,public;`
- **Result**: Service active/running, tracked email generation verified, DB connections working

## Prevention Checklist
- [ ] Never include `search_path` in DSN strings for psycopg2
- [ ] Set schema search_path at database level via `ALTER DATABASE ... SET search_path`
- [ ] Audit all systemd service files for DSN parameters
- [ ] Verify with `python3 -c "import psycopg2; psycopg2.connect(DSN)"` before deploying