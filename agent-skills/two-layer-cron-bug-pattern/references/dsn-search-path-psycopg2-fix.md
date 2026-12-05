# DSN search_path Pitfall in Systemd Service Files — psycopg2 Rejects search_path

## The Problem
psycopg2's `make_dsn()` function rejects `search_path` as an invalid connection option:
```
psycopg2.ProgrammingError: invalid dsn: invalid connection option "search_path"
```

This causes cron-spawned services to fail immediately on startup even though the scheduler (Layer 1) reports success.

## Affected Cron Jobs / Services (Sep 2026)
- `outreach-sender.service` (Oliabo Outreach Sender) — cron-dispatched via systemd timer
- Any AI-agent cron job using psycopg2 with DSN containing `search_path`

## Root Cause
psycopg2 parses DSN strings with a strict set of recognized parameters. `search_path` is a PostgreSQL session variable, NOT a libpq connection parameter. It cannot be passed in the DSN string.

## Layer 1 vs Layer 2 Detection
This is a **Layer 2 failure** (the job runs but produces zero output) that Layer 1 (scheduler health) completely misses:

- **Layer 1 (Scheduler)**: `last_run_at` recent, `last_status: ok` — the cron dispatcher successfully invoked the agent
- **Layer 2 (Execution)**: Agent process crashes immediately with `psycopg2.ProgrammingError` — no work produced

## Solution
**Set search_path at the database level** (one-time, persistent):
```bash
# Run as postgres superuser
sudo -u postgres psql -c "ALTER DATABASE ecosystem_central SET search_path = outreach,public;"
```

**Then use clean DSN without search_path in service file:**
```ini
# INVALID - will fail
Environment="ECOSYSTEM_CENTRAL_DSN=host=localhost dbname=ecosystem_central user=successbrian password=postgres port=5432 search_path=outreach,public"

# VALID - clean DSN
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

## Detection Pattern for Cron Job Audits
When auditing cron jobs that report `last_status: ok` but produce no output, check the service file DSN:

```python
# Quick audit for search_path in DSN environment variables
import json

with open('/home/successbrian/.hermes/profiles/altair/cron/jobs.json') as f:
    data = json.load(f)

for job in data.get('jobs', []):
    script = job.get('script', '')
    if script and script.endswith('.py'):
        # Check the actual script for DSN usage
        # OR check the service file if it's a systemd service
        pass

# Better: grep service files directly
# grep -r "search_path" /etc/systemd/system/*.service
```

## Prevention Checklist
- [ ] Never include `search_path` in DSN strings for psycopg2
- [ ] Set schema search_path at database level via `ALTER DATABASE ... SET search_path`
- [ ] Audit all systemd service files for DSN parameters
- [ ] Verify with `python3 -c "import psycopg2; psycopg2.connect(DSN)"` before deploying
- [ ] Add to Layer 2 verification: "Does the service actually produce output, or just start and crash?"