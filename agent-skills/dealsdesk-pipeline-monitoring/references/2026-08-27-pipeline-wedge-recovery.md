# DealsDesk Pipeline Wedge Recovery — 2026-08-27

## Incident Summary
- **deal_pipeline** last entry: 2026-08-26 11:06 (29h stale)
- **deals-api.service** crash-looping: 6,853+ restarts
- **Root cause**: Stale `deal_api.py` process (PID 2167) holding port 5050
- **Missing**: daily_runner cron (8 AM) wiped Aug 26, not restored

## Commands That Fixed It

### 1. Diagnose crash-loop
```bash
systemctl status deals-api.service --no-pager -l
# → "activating (auto-restart)" with restart counter 6853+
```

### 2. Find stale process on port 5050
```bash
ss -tlnp | grep 5050
# → LISTEN 0.0.0.0:5050 users:(("python3",pid=2167,fd=3))
ps -fp 2167
# → success+  2167  2159  0 06:27 ?  00:00:03 python3 deal_api.py
```

### 3. Kill and restart
```bash
sudo kill -9 2167
ss -tlnp | grep 5050 || echo "PORT 5050 FREE"
sudo systemctl restart deals-api.service
systemctl status deals-api.service --no-pager -l
# → Active: active (running)
```

### 4. Verify API
```bash
curl -s http://localhost:5050/api/v2/listings?tier=deal | head -5
# → Returns 33 deals
```

### 5. Ingest marketplace_listings → deal_pipeline
```bash
cd /home/dealsdesk/scripts
python3 data_ingestion_bridge.py
# → [BRIDGE] Ingested 500 listings into deal_pipeline
```

### 6. Verify pipeline status
```bash
psql -d ecosystem_central -c "SELECT status, COUNT(*) FROM deal_pipeline GROUP BY status ORDER BY COUNT(*) DESC;"
# → SCRAPPED 4880 | GRADED 2159 | DISCOVERED 500
```

### 7. Restore daily_runner cron
```bash
echo -e "\n# dealsdesk-daily-runner: Full daily cycle at 8 AM\n0 8 * * * root /usr/bin/python3 /home/dealsdesk/scripts/daily_runner.py >> /var/log/sbos/dealsdesk-daily.log 2>&1" | sudo tee -a /etc/cron.d/sbos-script-runners
```

### 8. Verify AnythingLLM (port 3001)
```bash
curl -s http://localhost:3001/api/ping
# → {"online":true}
```

## Key Learnings
- **Port 5050 conflict** is the #1 cause of deals-api crash-loop — deals_api.py hardcodes port 5050
- **data_ingestion_bridge.py** is the manual recovery for pipeline wedge (ingests 500 at a time)
- **daily_runner cron** in `/etc/cron.d/sbos-script-runners` is the authoritative location (not user crontab)
- **AnythingLLM** runs on port 3001 with `/api/v1` path — Meghan config uses `http://127.0.0.1:3001/api/v1`
- **Redis queue push**: Use temp file + `redis-cli -x lpush` to avoid shell escaping issues