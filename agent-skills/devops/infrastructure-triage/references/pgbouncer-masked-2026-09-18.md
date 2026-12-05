# pgBouncer Masked — MSV Scraper Mass Failure (2026-09-18)

## Symptom
ALL 10 `verified-msv-scraper@1-10` simultaneously crash-looping with:
```
psycopg2.OperationalError: connection to server at "127.0.0.1", port 6432 failed: Connection refused
```
All fail identically at startup. `msv-worker@*`, `msv-scraper@*`, `msv-firefox@*` also affected.

## Key Diagnostic Signal
**ALL scrapers fail with port 6432 refused simultaneously** = infrastructure root cause (pgBouncer down), NOT Playwright/Cloudflare (which would be individual browser errors, not connection refused).

## Root Cause
`pgbouncer.service` was **masked** in systemd (Reason: Unit masked). Port 6432 unreachable. Postgres on 5432 was healthy — only pgbouncer (6432) was down.

## Fix
```bash
sudo systemctl unmask pgbouncer.service
sudo systemctl reset-failed pgbouncer.service
sudo systemctl start pgbouncer.service
# Verify:
ss -tlnp | grep 6432
PGPASSWORD=your-password-here psql -h 127.0.0.1 -p 6432 -U successbrian -d people_unified -c "SELECT 1"
# Then restart affected scrapers:
for i in 1 2 3 4 5 6 7 8 9 10; do
  sudo systemctl reset-failed "verified-msv-scraper@$i.service"
  sudo systemctl start "verified-msv-scraper@$i.service"
done
```

## Why Masked Happens
pgbouncer can be masked by: `sudo systemctl mask pgbouncer.service` (symlink to /dev/null). Often from a prior failed state that got masked. Unix socket conflict can also cause issues (see SOUL.md notes).

## Related
- pgBouncer runs on port 6432, forwards to Postgres on 5432
- All MSV scraper scripts hardcode `port=6432` in DB_DSN
- pgBouncer auth fix: `references/pgbouncer-auth-fix.md` (different issue — auth failures, not masked)
- Enrichment service monitor at `devops/enrichment-service-monitor` also references this pattern
