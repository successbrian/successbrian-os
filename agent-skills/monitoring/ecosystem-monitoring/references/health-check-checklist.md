# :30 Ecosystem Health Check Checklist

## Check Order (2026-09-17 session)

Always check these systems in order, report the SIGNAL not the raw data:

1. **DealsDesk** — `SELECT COUNT(*) FROM successbrian_outbox WHERE agent='dealsdesk' AND created_at >= NOW() - INTERVAL '24 hours'`
   - Also check last record timestamp: `SELECT MAX(created_at) WHERE agent='dealsdesk'`
   - 6-hour cron cycle expected; if nothing for 8h+, investigate

2. **PostgreSQL DB writes** — Check `successbrian_outbox` for recent activity across all agents
   - Query `ecosystem_central` DB, NOT `altair` (cross-database refs fail)
   - Look for `telegram_message_id = -1` (failed deliveries)

3. **successbrian-svc** — `systemctl is-active successbrian-svc`
   - Check delivery success: `SELECT COUNT(*) WHERE telegram_message_id IS NOT NULL AND created_at >= NOW() - INTERVAL '24 hours'`
   - Check failures: `SELECT COUNT(*) WHERE telegram_message_id = -1`
   - Look for SSL errors in journalctl: `journalctl -u successbrian-svc -n 15`

4. **Meghan** — Check both `meghan` and `meghan-alpha` separately
   - `meghan-alpha` is the active overnight agent; `meghan` is dormant since 06:30
   - Check last activity: `SELECT MAX(created_at) WHERE agent IN ('meghan','meghan-alpha')`
   - meghan-intel-bridge runs every 5 min via cron — logs show "skipped 1 idle" pattern when no work

5. **AnythingLLM** — `curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:3000/api/health`
   - If 000: connection refused. If 404: wrong port (try :8081).
   - Check systemd: `systemctl is-active anythingllm`

6. **Resources** — `df -h`, `free -h`, `cat /proc/loadavg`, `nproc`
   - Disk >85%, Memory <5Gi available, Load > nproc:investigate

7. **Redis** — `redis-cli -h 127.0.0.1 -a RedisA2A2026SecurePass PING` (expect PONG)
   - Queue depth: `redis-cli -h 127.0.0.1 -a RedisA2A2026SecurePass LLEN successbrian:outbox`

## Push Pattern (to Redis → Telegram)

Use plain ASCII (no emoji) in `python3 -c` strings:

```python
import redis, json
r = redis.Redis(host="127.0.0.1", password="RedisA2A2026SecurePass", decode_responses=True)
r.lpush("successbrian:outbox", json.dumps({
    "from": "altair",
    "text": "your signal here",
    "priority": 2,
    "urls": []
}))
```

Priority dispatch:
- priority=1: 🔥 Issues requiring Brian's attention
- priority=2: ✅ Status updates / system health signals
- priority=3: Q? Questions (ONE at a time)

**Push questions ONE at a time, each as a separate lpush call** — so Brian can reply individually.

## Restart Limitations (2026-09-17)

- **Cannot kill root-owned processes** — `kill 56939` returns "Operation not permitted" when running as non-root. Root-owned agents (meghan_alpha_kilocode.py, meghan_processor.py) cannot be restarted from non-root cron.
- **Cannot read root-owned files** — `/root/meghan_alpha_kilocode.py` returns "Permission denied"
- **Cannot use systemctl restart** — "Interactive authentication required". Use `systemctl status` to verify only.
- **Terminal `&` backgrounding is BLOCKED** — Use `terminal(background=true, notify_on_complete=true)` instead.
