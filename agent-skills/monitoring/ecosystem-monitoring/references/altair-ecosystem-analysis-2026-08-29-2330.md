# Altair Ecosystem Analysis — 2026-08-29 23:30 CDT

## :30 Past Hour Check — Summary

**DealsDesk**: 2 outbox msgs/24h (last 13:33). Content shows 522 + 364 new eBay finds today. Production healthy, reporting light.

**PostgreSQL**: ✅ Writes succeeding. 364 msgs to successbrian_outbox in last hour. Table in `ecosystem_central.public.successbrian_outbox` (canonical).

**successbrian-svc**: ✅ Daemon running (systemd active). `pg_to_redis_outbox_bridge.py` running (PIDs 51292, 51313). But Redis queue "successbrian:outbox" appears empty — delivery path needs verification.

**Meghan**: ⚠️ 8,639 msgs/24h (last 23:31). Content: "Cycle #N decision" with empty JSON `{}`. Last substantive decision: Aug 22. Possible heartbeat spam or bug. **Question pushed to Brian (priority=3).**

**AnythingLLM**: ✅ **FIXED** — was on port 3001, now on 3000 (200 OK). Docker proxy on 3002→3000 returns 404 (expected). Server `.env` had `SERVER_PORT='3001'`; changed to `3000` and restarted.

**Resources**: Disk 83% (1.5T/1.8T) — tight but stable. RAM 18/90GB used — healthy. Swap 17/201GB.

**Gateway Cascade**: ⚠️ STILL ACTIVE — 16+ `gateway run --replace` processes across profiles (dealsdesk, oliabo-*) alongside 30+ systemd `hermes-gateway-*` services = duplication. Cron launches before old dies. Aug 11 directive: "Kill all + restart single clean gateway" — NOT DONE. **Question pushed to Brian (priority=3).**

**A2A Hub**: 22 agents registered, all heartbeats current (<5s ago).

## Key Commands Run

```bash
# AnythingLLM fix
sed -i "s/SERVER_PORT='3001'/SERVER_PORT='3000'/" /home/successbrian/anything-llm/server/.env
kill 57356; sleep 3; cd /home/successbrian/anything-llm/server && nohup node index.js > /tmp/anythingllm.log 2>&1 &
curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:3000/api/v1/health  # 200 OK
```

```sql
# Outbox queries (ecosystem_central, NOT leads_db)
SELECT agent, COUNT(*) as msg_count, MAX(created_at) as last_created
FROM public.successbrian_outbox
WHERE created_at > NOW() - INTERVAL '24 hours'
GROUP BY agent ORDER BY last_created DESC;
```

```bash
# Gateway cascade check
ps aux | grep 'gateway run --replace' | grep -v grep | wc -l  # 16+
systemctl list-units --type=service --state=running | grep hermes-gateway  # 30+ services
```

## Redis Queue Pushes

1. **Analysis update** (priority=2) — full signal-level summary
2. **Question 1** (priority=3) — Meghan's 8,639 empty-JSON msgs: bug or expected?
3. **Question 2** (priority=3) — Gateway cascade + Telegram delivery verification: A/B/C options

## Verification

- AnythingLLM port 3000: HTTP 200 on `/api/v1/health` and `/api/v1/workspace`
- Port 3001: HTTP 000 (dead)
- Redis queue: Analysis + 2 questions pushed successfully