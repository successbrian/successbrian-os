# Meghan Bridge & Outbox Architecture (Aug 28, 2026)

## Three-Stage Meghan Decision Flow

```
intel_buffer (PostgreSQL public.intel_buffer)
    ↓ [meghan_intel_bridge.py — cron */5, batch=10]
successbrian:outbox (Redis list)
    ↓ [successbrian-svc daemon — BLPOP loop]
Brian's Telegram
```

## The Two PostgreSQL Outbox Tables

| Table | Schema | Purpose | Meghan Writes Here? |
|-------|--------|---------|-------------------|
| `successbrian_os.outbox` | ecosystem_central | Source-side "I want to send" queue | NO — writes to Redis |
| `public.successbrian_outbox` | ecosystem_central | Telegram delivery audit trail | NO — successbrian-svc writes after send |

**Meghan's bridge writes ONLY to Redis.** Querying PostgreSQL for Meghan activity will always return 0 — this is correct, not a failure.

## Check Meghan Health

```bash
# Redis queue depth (has messages = bridge is working)
redis-cli -a RedisA2A2026SecurePass LLEN successbrian:outbox

# Sample Meghan messages in queue
redis-cli -a RedisA2A2026SecurePass LRANGE successbrian:outbox 0 9 | python3 -c "
import sys,json
for line in sys.stdin:
    try:
        m=json.loads(line)
        print(m.get('from','?'),':',m.get('text','')[:60])
    except: pass
"

# intel_buffer size
psql -d ecosystem_central -t -c "SELECT COUNT(*), MAX(created_at) FROM public.intel_buffer;"

# Meghan bridge log
tail -5 /home/successbrian/logs/meghan_intel_bridge.log
```

## The False Alarm Pattern

When running hourly ecosystem analysis:
- ❌ `psql ... SELECT COUNT(*) FROM successbrian_os.outbox WHERE source_agent='meghan'` → **always 0** — she doesn't write there
- ❌ `psql ... SELECT COUNT(*) FROM public.successbrian_outbox WHERE agent='meghan'` → **always 0** — that's the Telegram audit, successbrian-svc writes after delivery
- ✅ Check Redis: `redis-cli ... LLEN successbrian:outbox` → actual queue depth

## The successbrian-svc Daemon

- **PID:** 46429
- **Binary:** `/home/successbrian/.local/bin/successbrian-svc`
- **Service:** `successbrian-svc.service` (enabled, running since Aug 27 21:57 CDT)
- **Redis key:** `successbrian:outbox` (BLPOP consumer — reads and removes)
- **Telegram token:** from `~/.hermes/profiles/altair/auth.json` → `telegram.bot_token`
- **Log:** `journalctl -u successbrian-svc --no-pager -n 10`

**Last confirmed delivery (Aug 28 12:00 CDT):** msg_id 113502 at 11:56 CDT

## The MSV Throughput Monitor Failure (Aug 28, 2026)

`msv-throughput-check.service` exits with code 1 (systemd FAILED) when `on_track=False`, even though:
- Pipeline IS running (25 workers active)
- Throughput IS happening (just below target)

**Current numbers:**
- Actual: 525/h
- Target: 2708/h
- Pending queue: 699,088 people (~55 days at current rate)

**Options for Brian:**
- A) Lower the target to 525/h (set realistic baseline)
- B) Remove the `exit(1)` on `on_track=False` (warn but don't fail)
- C) Keep as-is (acceptable to show BEHIND as failure)
- D) Disable until throughput tuned

**To check:**
```bash
journalctl -u msv-throughput-check.service --no-pager -n 5
systemctl status msv-throughput-check.service
```

## Systemd Failed Sessions (Non-Critical)

```
session-c7803.scope   failed  (root SSH session, Aug 22)
session-c7813.scope   failed  (root SSH session, Aug 22)
```

Can be cleared: `systemctl reset-failed session-c7803.scope session-c7813.scope`
