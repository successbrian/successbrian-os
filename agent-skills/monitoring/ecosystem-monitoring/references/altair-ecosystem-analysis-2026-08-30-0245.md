# Altair Ecosystem Analysis — 02:45 CDT, Aug 30 2026

## Signal (priority=1 issues)
- **dealsdesk-weekly**: HTTP 402 Insufficient Balance (kilocode provider). DeepSeek balance $11.38 below $13 floor. Next run 13:00 today.
- **dealsdesk-price-freshness-weekly**: PostgreSQL auth error to 100.118.53.47:5432 (no password). Next run Aug 31 06:00.
- **Disk**: 83% used (297G/1.8T) — warning level, not critical.

## Signal (priority=2 updates)
- **Meghan Alpha**: RUNNING (2 procs: PIDs 43416, 45857), 8,639 outbox msgs/24h, last push 02:31:17 — actively pushing decisions.
- **successbrian-svc**: ACTIVE (PID 46429), delivering every ~500ms. Last delivery: msg_id 122918 @ 02:31:17. Redis queue empty (LLEN=0), 0 undelivered PG rows — pipeline fully healthy.
- **AnythingLLM**: Port 3000, API responding (online=true). NOT port 3001.
- **PostgreSQL**: ecosystem_central writes succeeding. marketplace_listings last updated 02:28:20 (53 new today: 39 eBay Browse API + 14 ebay).
- **Memory**: 13Gi/90Gi used, 76Gi free — healthy. Load avg 28.85 — normal.
- **DealsDesk**: Gateway running (PID 27300), agent running (PID 36922). 53 new eBay finds today in marketplace_listings (NOT in outbox — outbox only has 2 summary msgs).
- **A2A hub**: `ecosystem_central.altair.a2a_agents` — only 3 registered (dealsdesk, content-factory, oliabo-lead), all online. ~16 gateways running but not registered.

## Fixes Applied
1. **Installed 9 missing Python packages** into hermes-agent venv (`/home/successbrian/.hermes/hermes-agent/venv/`): sqlalchemy, asyncpg, selectolax, aiolimiter, structlog, apscheduler, asyncssh, pybreaker, blinker. Fixed craigslist-local-pipeline cron (`ModuleNotFoundError: No module named 'sqlalchemy'`). Next run 04:00. KEY LEARNING: Hermes CLI cron runner uses the hermes-agent venv Python, NOT `/usr/bin/python3`.
2. **Created symlink** `/home/agents/workspace/scripts/ecosystem_health.py` → `/home/successbrian/.hermes/profiles/altair/scripts/ecosystem_health.py`. Fixed altair-ecosystem-health cron (`Script not found`). Next run 03:00. KEY LEARNING: Hermes CLI resolves `script:` paths relative to `/home/agents/workspace/scripts/`, not the configured `workdir`.

## Questions Pushed (priority=3)
- Q1: DeepSeek 402 billing — add funds or switch to fallback? Also: add fallbacks to 14 profiles missing them (including meghan-CEO)?
- Q2: A2A hub registration gap — 3 agents registered vs 16 running. Bug or intentional?

## Redis Push Verification
- Main report: `Delivered altair (msg_id=122959)` @ 02:42:46
- Q1: `Delivered altair (msg_id=122960)` @ 02:42:47
- Q2: still in Redis queue, will be delivered next

## Key Commands Used
```bash
# Redis queue check
redis-cli -a RedisA2A2026SecurePass LLEN successbrian:outbox

# PG outbox (ecosystem_central, NOT leads_db)
sudo -u postgres psql -d ecosystem_central -c "SELECT agent, COUNT(*) FROM successbrian_outbox WHERE created_at > NOW() - INTERVAL '24 hours' GROUP BY agent"

# Check venv packages
/home/successbrian/.hermes/hermes-agent/venv/bin/python3 -c "import sqlalchemy"

# Install into venv
/home/successbrian/.hermes/hermes-agent/venv/bin/python3 -m pip install sqlalchemy asyncpg blinker

# AnythingLLM health
curl -s http://127.0.0.1:3000/api/ping  # returns {"online":true}

# A2A agents table (altair schema, NOT public)
sudo -u postgres psql -d ecosystem_central -c "SELECT agent_name, status FROM altair.a2a_agents"
```
