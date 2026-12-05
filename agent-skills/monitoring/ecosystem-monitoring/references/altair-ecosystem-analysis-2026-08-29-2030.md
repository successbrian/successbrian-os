# Aug 29, 2026 — 20:30 CDT (:30 past the hour) Ecosystem Analysis

## Key Metrics

| System | Status | Key Numbers |
|--------|--------|------------|
| DealsDesk | ✅ NOMINAL | 2 outbox msgs (24h), 648 marketplace_listings today, last at 18:39:43 |
| PostgreSQL | ✅ NOMINAL | ecosystem_central + people_unified active, INSERT/SELECT running |
| successbrian-svc | ✅ NOMINAL | PID 46429, all 20,490 msgs delivered (0 pending) |
| Meghan | ✅ NOMINAL | meghan-alpha: 8,635 msgs (24h), last at 20:45:59 |
| AnythingLLM | ✅ NOMINAL | Port 3001, `{"online":true}`, running 14h |
| Disk/Memory | ⚠️ OK | Disk 83% (301G free), Mem 77Gi available |

## Notable Findings

### 1. Outbox Delivery Chain Confirmed Healthy
- `pg_outbox_bridge.py` (PID 22400) = systemd-managed `pg-outbox-bridge.service`
- `pg_to_redis_outbox_bridge.py` (PID 51313) = plain background process (NOT systemd)
- `successbrian-svc` (PID 46429) = Redis → Telegram delivery
- All 20,490 outbox records have `telegram_message_id` set (0 pending)

### 2. AnythingLLM Port Correction
- Service runs on **port 3001** (configured in `server/.env` as `SERVER_PORT='3001'`)
- Port 3000 returns 000 (connection refused) — do NOT use for health checks
- API endpoint: `curl -s http://127.0.0.1:3001/api/ping` → `{"online":true}`

### 3. Meghan Agent Naming
- Active agent is `meghan-alpha` (agent column in outbox)
- Legacy `meghan` agent exists but is not the active decision engine
- Health check query must use `agent LIKE 'meghan%'` or specifically `meghan-alpha`

### 4. Stale --replace Gateway Processes
- 25 stale `gateway run --replace` processes from Aug 12-15
- Each consumes ~80MB RAM (~2GB total)
- Active profile gateways do NOT use --replace
- Safe to kill: `kill -9 <pid>` for each stale process

### 5. DealsDesk Data Flow
- Real eBay data flows through `deal_api.py` (localhost:5050) → `marketplace_listings`
- Outbox messages from dealsdesk are daily summaries (not individual listings)
- Today: 648 new marketplace_listings, 0 steal/insane tier in summary

### 6. Redis Queue Status
- `successbrian:outbox` depth: 0 (fully drained)
- No pubsub channels active
- Queue flow: PG outbox → pg_outbox_bridge → Redis → successbrian-svc → Telegram

## Commands Run

```bash
# Outbox queries (ecosystem_central DB)
psql -d ecosystem_central -t -c "SELECT count(*) FROM successbrian_outbox WHERE agent='dealsdesk' AND created_at >= now() - interval '24 hours';"
psql -d ecosystem_central -t -c "SELECT count(*) FROM successbrian_outbox WHERE agent LIKE 'meghan%' AND created_at >= now() - interval '24 hours';"
psql -d ecosystem_central -t -c "SELECT count(*) FROM successbrian_outbox WHERE telegram_message_id IS NULL;"

# AnythingLLM health
curl -s http://127.0.0.1:3001/api/ping

# Process checks
ps aux | grep 'gateway run --replace' | grep -v grep | wc -l
systemctl status successbrian-svc --no-pager -n 5
systemctl status pg-outbox-bridge --no-pager -n 3
ps aux | grep pg_to_redis_outbox_bridge | grep -v grep

# Resource checks
df -h /
free -h
```
