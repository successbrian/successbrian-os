# MSV Throughput Monitor & Outbox Architecture Notes

## MSV Throughput Monitor — Exit Code Issue (Aug 28, 2026)

The `msv-throughput-check.service` (systemd timer: hourly) checks MSV pipeline throughput against a target of 2708/h.

**Current state (Aug 28):**
- Current throughput: 525/h
- Target: 2708/h
- Pending queue: 699,088 people
- At 525/h → ~55 days to clear backlog

**The problem:** The service script exits with code 1 (failure) when `on_track=False`, even though:
- The pipeline IS running (25 workers active)
- MSV scrapers ARE producing (though below target)
- This is a throughput *gap*, not a system crash

**Diagnostic output from journalctl:**
```
[MSV-THROUGHPUT] pending=699088 in_progress=49 hourly=525/h target=2708/h on_track=False notes=BEHIND — 525/h (target 2708/h)
systemd: msv-throughput-check.service: Failed with result 'exit-code'.
```

**Question for Brian:**
- Lower the target to 525/h (realistic baseline)?
- Remove the failure exit code so it never shows as failed?
- Keep it as-is (acceptable to show BEHIND state as failed)?
- Disable entirely until throughput is tuned?

**Technical note:** The "699K pending" includes all pipeline stages — people who have been contacted, people being enriched, people in various queues. Not all are stuck; some are intentionally in-progress or held for quality gates.

---

## Outbox Architecture — Two Parallel Systems

There are TWO outbox systems, and conflating them causes false alarms:

### System 1: PostgreSQL `successbrian_os.outbox`
- **Database:** `ecosystem_central`
- **Schema:** `successbrian_os.outbox`
- **Columns:** `id`, `source_agent`, `message_type`, `target_agent`, `subject`, `body`, `priority`, `delivered_at`, `created_at`
- **Writers:** `pg_to_redis_outbox_bridge.py` (bridges PG → Redis), some direct writers
- **24h stats (Aug 28):** `sbos-watcher: 288`, `dealsdesk: 37`, `lyra: 35`, `meghan: 0`
- **Meghan note:** Meghan's bridge writes directly to Redis, NOT to this table. Zero `meghan` entries here is CORRECT, not a failure.

### System 2: Redis `successbrian:outbox`
- **Key:** `successbrian:outbox` (Redis list)
- **Auth:** password `RedisA2A2026SecurePass`
- **Writers:** `meghan_intel_bridge.py` (intel_buffer → Redis), `pg_to_redis_outbox_bridge.py`
- **Reader:** `successbrian-svc` (delivers to Telegram)
- **24h stats (Aug 28 12:00):** `meghan-alpha: 30`, `altair: 1`
- **Meghan note:** Meghan's 30 decisions ARE HERE. Bridge runs every 5 minutes, writes 10 at a time.

### Meghan Decision Flow
```
intel_buffer (PostgreSQL public.intel_buffer)
    ↓ [meghan_intel_bridge.py, every 5 min]
successbrian:outbox (Redis) ← THIS IS WHERE DECISIONS GO
    ↓ [successbrian-svc daemon, ~instant]
Brian's Telegram
```

### successbrian-svc Daemon
- **Binary:** `/home/successbrian/.local/bin/successbrian-svc`
- **Systemd:** `successbrian-svc.service` (enabled, running)
- **PID:** 46429
- **Last delivery:** msg_id 113502 at 11:56 CDT
- **Log:** `journalctl -u successbrian-svc`
- **Telegram token source:** `~/.hermes/profiles/altair/auth.json` → `telegram.bot_token`

### Key Query Patterns

```bash
# Meghan decisions in Redis (correct system)
redis-cli -a RedisA2A2026SecurePass LRANGE successbrian:outbox 0 99 | python3 -c "
import sys, json
for line in sys.stdin:
    try:
        m = json.loads(line)
        if 'meghan' in m.get('from','').lower():
            print(m.get('from'), ':', m.get('text','')[:60])
    except: pass
"

# What agents have written to PG outbox (24h)
psql -d ecosystem_central -t -c "
SELECT source_agent, COUNT(*) 
FROM successbrian_os.outbox 
WHERE created_at >= NOW() - INTERVAL '24 hours' 
GROUP BY source_agent 
ORDER BY COUNT(*) DESC;"

# Meghan intel_buffer size
psql -d ecosystem_central -t -c "SELECT COUNT(*) FROM public.intel_buffer;"

# Check successbrian-svc recent delivery
journalctl -u successbrian-svc --no-pager -n 10
```

### Why "0 Meghan decisions in PostgreSQL" Was Wrong
When checking "is Meghan running?", the correct query is Redis:
```bash
redis-cli -a RedisA2A2026SecurePass LLEN successbrian:outbox
```
Not the PostgreSQL outbox (she doesn't write there). Querying the wrong system gave a false alarm.

---

## Systemd Failed Services (Aug 28)

Two root session leftovers:
```
session-c7803.scope   failed  (Aug 22)
session-c7813.scope   failed  (Aug 22)
```

These are root SSH login session scopes that failed. Not critical but ugly. Can be cleared with:
```bash
systemctl reset-failed session-c7803.scope session-c7813.scope
```

The `msv-throughput-check.service` failure is separate (design issue, not session garbage).
