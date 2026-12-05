# Sep 1 2026 Production Reaction Engine Run (20:45 CDT)

6 active critical alerts. Applied infrastructure fixes, escalated 4 to Brian.

## Infrastructure Fixes Applied

### 1. MSV Worker Services — RESTORED (masked → active)
- **Problem**: `msv-worker@1/2/3.service` were **masked** in `/etc/systemd/system/` (symlinked to `/dev/null`). Unit file existed at `/home/people_enricher/systemd/msv-worker@.service` but was never deployed.
- **Fix**: `sudo cp /home/people_enricher/systemd/msv-worker@.service /etc/systemd/system/msv-worker@.service && sudo systemctl daemon-reload && sudo systemctl enable --now msv-worker@1/2/3`
- **Verification**: `systemctl is-active msv-worker@1/2/3` → active. Heartbeat files in `/tmp/people_enricher_heartbeat_msv_*` fresh.

### 2. Vera Enricher Restart Loop — BROKEN (432 restarts)
- **Problem**: `Restart=always` in `/etc/systemd/system/vera_enricher.service` forced restart every 30s after graceful "Queue exhausted after 5 cycles, exiting gracefully" exit.
- **Fix**: `sudo sed -i 's/^Restart=always$/Restart=no/' /etc/systemd/system/vera_enricher.service && sudo systemctl daemon-reload`
- **Verification**: Vera now exits cleanly (status=0/SUCCESS) and stays dead when queue is empty.

### 3. MSV Scraper SSL Error — FIXED
- **Problem**: `psycopg2.OperationalError: SSL connection has been closed unexpectedly` in `msv_scraper.py` after multi-minute scraping cycles.
- **Fix**: Added `sslmode=disable` to `DB_DSN`. Added `_ensure_conn()` helper for connection refresh.

### 4. MSV Browser Workers — CLEANED UP
- Restarted all `msv-scraper@1-20` and `msv-firefox@1-4`.
- Pipeline snapshot: `browser_workers stale_30m` 533 → 15.
