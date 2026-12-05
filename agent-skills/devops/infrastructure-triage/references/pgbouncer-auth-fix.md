# pgBouncer Auth Troubleshooting

## Symptom
Services connecting via pgBouncer (port 6432) fail with `FATAL: "trust" authentication failed`.

## Root Cause
The connecting database user is missing from `/etc/pgbouncer/userlist.txt`. Default entries: `successbrian`, `memory_writer`. Any other user (e.g., `altair`) must be explicitly added.

## Fix
```bash
# 1. Add the missing user (empty password = trust auth)
echo '"username" ""' | sudo tee -a /etc/pgbouncer/userlist.txt

# 2. Restart pgBouncer (MUST run as postgres user, not root)
sudo -u postgres /usr/sbin/pgbouncer /etc/pgbouncer/pgbouncer.ini

# 3. Verify
PGPASSWORD=your-password-here psql -h 127.0.0.1 -p 6432 -U username -d dbname -c "SELECT 1"
```

## Known Incident: 2026-09-16
- **Impact**: Aggregator daemon at `/home/people_enricher/scrapers/aggregator.py` crashed on startup, blocking DealsDesk enrichment pipeline for ~26 hours
- **Cause**: `altair` user was not in pgBouncer userlist.txt; aggregator hardcodes `port: 6432` and user `altair`
- **Resolution**: Added `"altair" ""` to userlist, restarted pgBouncer as postgres user
- **Lesson**: Any service account connecting through pgBouncer must have an entry in userlist.txt. Check this BEFORE debugging deeper pipeline issues.

## Related
- Aggregator daemon: `/home/people_enricher/scrapers/aggregator.py` (DB_PARAMS hardcodes port 6432, user altair)
- DealsDesk processes: `/home/dealsdesk/dealsdesk_agent.py` and related scripts
