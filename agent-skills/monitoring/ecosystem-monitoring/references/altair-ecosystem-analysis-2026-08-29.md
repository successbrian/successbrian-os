# Altair Ecosystem Analysis - 2026-08-29 (06:34 CDT)

## Summary
- **DealsDesk**: 2 new eBay finds in last 24h (last at 03:55 CDT). deal-desk-cycle IS running (last ok at 06:31). Very low throughput.
- **PostgreSQL**: Active, 59 connections. No issues.
- **successbrian-svc**: Active and delivering in real-time. msg_id 118038 delivered just now. 0 unsent backlog.
- **Meghan-alpha**: BLASTING — 8,669 messages in 24h, 100% delivered. Not silent at all.
- **AnythingLLM**: Running on port 8888 (NOT 3030). /api/health returns OK.
- **Disk/Memory**: Disk 81% (344GB free on 1.8T). RAM 71GB available of 90GB. Swap 16GB used of 201GB.
- **Redis queue**: Empty (0 items). All outbox delivered.

## Critical Corrections from Past Assumptions
- Meghan's agent name is `meghan-alpha`, NOT `meghan`. Previous sessions flagged her as silent — wrong table/query.
- AnythingLLM port is **8888**, not 3030. Port 3030 = connection refused.
- successbrian_outbox is in `ecosystem_central.public`, NOT `leads_db`.
- Outbox has NO `sent_at` column — delivery tracked via `telegram_message_id IS NULL`.

## Cron Failures Found (8 failing jobs, 5 script-not-found)
- ecosystem_health.py missing: `/home/agents/workspace/scripts/ecosystem_health.py`
- summit_monday_execution.py broken: `NameError: name 'os' is not defined` (missing `import os`)
- coin-promoter-scout.py: `FATAL: can't adapt type 'dict'` (psycopg2 list issue — use `psycopg2.extras.Json()`)
- telemetry_summary.py, fleet-research-hook.py, question_loop.py, intel-scraper.py, cross-system-broadcaster.py, research-broadcaster.py: missing or blocked

## DeepSeek Config Drift (3 jobs failing)
- altair-deep-research-daily, monetization-manager-heartbeat, skill-discovery-daily
- Cause: DeepSeek balance < $13 floor → global config changed from deepseek to kilocode → unpinned jobs fail
- Fix: pin to kilocode or pause the job

## Commands Used This Session
```bash
# Outbox query (ecosystem_central, NOT leads_db)
psql -U successbrian -h /var/run/postgresql -d ecosystem_central -c "SELECT agent, COUNT(*) as total, COUNT(*) FILTER (WHERE telegram_message_id IS NULL) as unsent, MAX(created_at) as last_created FROM successbrian_outbox WHERE created_at >= NOW() - INTERVAL '24 hours' GROUP BY agent ORDER BY last_created DESC;"

# AnythingLLM health (port 8888, not 3030)
curl -s --max-time 5 http://127.0.0.1:8888/api/health

# Redis queue check
redis-cli -a RedisA2A2026SecurePass llen successbrian:outbox

# successbrian-svc recent logs
journalctl -u successbrian-svc --no-pager -n 20

# Hermes cron list (all profiles)
hermes cron list

# Find cron job in jobs.json
grep -n "DealsDesk daily procurement" /home/successbrian/.hermes/profiles/altair/cron/jobs.json

# Push to Redis
python3 -c "import redis, json; r=redis.Redis(host='127.0.0.1', password='RedisA2A2026SecurePass', decode_responses=True); r.lpush('successbrian:outbox', json.dumps({'from':'altair','text':'...','priority':2,'urls':[]}))"
```
