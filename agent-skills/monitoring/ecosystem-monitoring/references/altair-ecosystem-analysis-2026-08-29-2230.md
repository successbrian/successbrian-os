# Altair Ecosystem Analysis — Aug 29, 22:30 CDT

## SIGNAL (what matters)
- **DealsDesk**: 538 eBay finds scraped today (marketplace_listings), 0 promoted to deal_pipeline as Steal/Insane tier. dealsdesk-agent rate-limited (0 finds/cycle). Last outbox write 13:33 (9h ago).
- **successbrian-svc**: 8,738 sent in 24h, last @22:32 — healthy.
- **Meghan**: 8,634 outbox entries, last @22:30:54 — healthy.
- **AnythingLLM**: 200 OK on port 3001.
- **Resources**: Disk 83% (297G free), Mem 12Gi/90Gi (77Gi avail), Load 16.41.

## Key Commands Run
```bash
# DB queries (table is in ecosystem_central, NOT leads_db)
psql -d ecosystem_central -c "SELECT COUNT(*) FROM successbrian_outbox WHERE agent='dealsdesk' AND created_at >= NOW() - INTERVAL '24 hours';"
psql -d ecosystem_central -c "SELECT agent, MAX(created_at) as last_write, COUNT(*) as total_24h FROM successbrian_outbox WHERE created_at >= NOW() - INTERVAL '24 hours' GROUP BY agent ORDER BY last_write DESC;"
psql -d ecosystem_central -c "SELECT COUNT(*) as total, COUNT(*) FILTER (WHERE created_at >= CURRENT_DATE) as today FROM marketplace_listings;"
psql -d ecosystem_central -c "SELECT source, COUNT(*) FROM marketplace_listings WHERE created_at >= CURRENT_DATE GROUP BY source ORDER BY COUNT(*) DESC;"
psql -d ecosystem_central -c "SELECT tier, COUNT(*) FROM deal_pipeline GROUP BY tier ORDER BY tier;"

# Service checks
systemctl is-active successbrian-svc  # "active"
systemctl is-active deals-api.service  # "active" (deal_api.py, PID 46843)
systemctl is-active dealsdesk-agent.service  # "active" (Hermes gateway, PID 36922)
curl -s --max-time 10 -o /dev/null -w "%{http_code}" http://localhost:3001/api/health  # 200
curl -s --max-time 5 http://localhost:8080/health  # dealsdesk gateway: {"status":"healthy"}
redis-cli -a "RedisA2A2026SecurePass" ping  # PONG

# Agent rate-limit detection
journalctl -u dealsdesk-agent.service --since "1 hour ago" --no-pager -n 20
# Red flags: "Rate limited — will retry next cycle" (every ~3s)
# "New: 0 | Total hits: 0 | Scanned: 23" (scanning but finding nothing)

# Pipeline grader
tail -10 /home/successbrian/logs/pipeline_grader_cron.log
# "DONE: Graded 0 deals" — Remaining: 0 means no ungraded deals in deal_pipeline
```

## DealsDesk Architecture (confirmed)
- `dealsdesk-agent.service` (PID 36922) — Hermes A2A gateway, rate-limited on eBay API
- `deals-api.service` (PID 46843) — runs `deal_api.py`, independent eBay scraper feeding marketplace_listings
- `marketplace_listings` table: 836 new today (538 eBay), real volume metric
- `deal_pipeline`: 7,543 total (2063 Steal, 368 Insane), only 2 new today (both NON-HW)
- `pipeline_grader.py` runs every 10min via system crontab — grading 0 deals each time

## Redis Push Format
```python
import redis, json
r = redis.Redis(host="127.0.0.1", password="RedisA2A2026SecurePass", decode_responses=True)
r.lpush("successbrian:outbox", json.dumps({
    "from": "altair",
    "priority": 2,
    "text": "...",
    "urls": []
}))
```
Priorities: 1=issues, 2=updates, 3=questions. Push each question as a separate priority=3 message.