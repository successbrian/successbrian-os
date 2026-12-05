# successbrian-svc — Telegram 4096-char truncation fix (Aug 27, 2026)

## Symptom

- `journalctl -u successbrian-svc --since "10 minutes ago" | grep -E "sendMessage HTTP 400|Failed delivery"` shows 4-6 repeating lines
- `LLEN successbrian:outbox` growing or stuck despite new items being added by `pg_to_redis_outbox_bridge.py`
- `telegram_message_id` rows in `ecosystem_central.public.successbrian_outbox` stop advancing for `from=logbeagle` specifically
- `sbos-watcher` may flag any agent as "silent 6+ hours" — false positive, their outbox messages are also failing the 4096 check
- Brian hasn't received any Telegram messages from logbeagle in days/weeks

## Root cause

`successbrian-svc` calls Telegram `sendMessage` with `parse_mode=Markdown` and no length guard. Telegram's hard limit is **4096 chars**; over that, the API returns `HTTP 400 {"description":"Bad Request: message is too long"}`. The svc's retry path re-queues up to 3 times then drops the message silently (no DLQ, no admin alert). The 4,000-8,000 char logbeagle JSON dumps (`throughput_drop`, `error_spike`, `silence`, with nested `root_cause_chain` arrays) have been failing this way since at least Jul 21 2026.

## Why this was hard to spot

- The svc is logging HTTP 400 but not pageing anyone
- The retry loop masks the failure: it looks like a transient blip, not a permanent hard-fail
- Queue size appears "stuck" not "growing" because Telegram rate-limit (1 msg/sec/chat) and svc drain rate (10 msg/min) roughly cancel out
- 12,600 items piled up in `successbrian:outbox` between Jul 21 and Aug 16 — all from a single recurring 402-Insufficient-Balance error storm in logbeagle/lyra

## Reproduction (proves the bug, safe to re-run)

```bash
# Read first item from the live queue and send it as the svc would
python3 <<'PYEOF'
import json, redis, urllib.request, urllib.error

TOKEN = open('/home/successbrian/.hermes/profiles/altair/auth.json').read()
import json as _j
TOKEN = _j.loads(TOKEN)['telegram']['bot_token']

r = redis.Redis(host='127.0.0.1', port=6379, password='RedisA2A2026SecurePass', decode_responses=True)
text = r.lindex('successbrian:outbox', 0)
d = json.loads(text)
msg_text = d.get('text','')

def _md_escape(s):
    return str(s).replace("\\", "\\\\").replace("_", "\\_").replace("*", "\\*").replace("[", "\\[").replace("`", "\\`")

body = f"🟡 *[{d.get('from','?')}]* {_md_escape(msg_text)}\n_Reply to this or @{d.get('from','?')} to respond_"
print(f'body length: {len(body)} chars')

req = urllib.request.Request(
    f"https://api.telegram.org/bot{TOKEN}/sendMessage",
    data=json.dumps({"chat_id": "1116052367", "text": body, "parse_mode": "Markdown",
                     "disable_web_page_preview": True}).encode(),
    headers={"Content-Type": "application/json"})
try:
    urllib.request.urlopen(req, timeout=10)
    print('OK')
except urllib.error.HTTPError as e:
    print(f'HTTP {e.code}: {e.read().decode()[:200]}')
PYEOF
# If body length > 4096 and response is "message is too long" — the bug is real.
```

## Fix (applied)

Patch `fmt()` in `/home/successbrian/.local/bin/successbrian-svc` to truncate at build time. The check must run AFTER `_md_escape` (escapes can grow strings when text contains `_`, `*`, `[`, or `` ` ``). 200-char headroom is required for the truncation marker + reply hint:

```python
TG_MAX = 4096  # Telegram sendMessage hard limit

def fmt(msg):
    agent = _md_escape(msg.get("from", "unknown"))
    text = _md_escape(msg.get("text", msg.get("message", "")))
    priority = msg.get("priority", 2)
    urls = msg.get("urls", [])
    icon = "\U0001f534" if priority == 1 else "\U0001f7e1" if priority == 2 else "\U0001f4cb"
    body = f"{icon} *[{agent}]* {text}"
    if urls:
        body += "\n" + "\n".join(_md_escape(u) for u in urls[:3])
    body += f"\n\n_Reply to this or @{agent} to respond_"
    # Telegram sendMessage hard limit is 4096 chars. Truncate if needed
    # (was causing HTTP 400 'message is too long' on logbeagle 8KB+ payloads).
    if len(body) > TG_MAX:
        keep = TG_MAX - 200  # leave room for the truncation marker + reply hint
        body = body[:keep] + "\n\n_…(truncated)_"
    return body, msg.get("from", "unknown")
```

The marker uses Markdown italics (`_…(truncated)_`) so it survives the same `parse_mode=Markdown` that the body is sent with.

## Restart sequence

`systemctl restart successbrian-svc` is unreliable because the unit's Type=simple + busy D-Bus can cause "Connection timed out" even though the service IS restarting. Use the manual sequence:

```bash
PID=$(pgrep -f successbrian-svc | head -1)
echo "Killing PID $PID"
kill -9 $PID
sleep 2
# If the unit is still "activating" after kill, start it:
systemctl start successbrian-svc
sleep 4
systemctl is-active successbrian-svc  # expect: active
```

Wait for "Delivered" log lines before declaring victory.

## Verification (post-fix)

```bash
# 1. Syntax sanity
python3 -c "import ast; ast.parse(open('/home/successbrian/.local/bin/successbrian-svc').read())"

# 2. Live journal: no more HTTP 400s, Delivered count climbing
journalctl -u successbrian-svc --since "1 minute ago" --no-pager | grep -c "sendMessage HTTP 400"
# expect: 0
journalctl -u successbrian-svc --since "1 minute ago" --no-pager | grep -c "Delivered"
# expect: > 0 (typically 5-10/min for a normal logbeagle cycle)

# 3. Queue size should SHRINK
SIZE1=$(redis-cli -h 127.0.0.1 -a RedisA2A2026SecurePass --no-auth-warning llen successbrian:outbox)
sleep 60
SIZE2=$(redis-cli -h 127.0.0.1 -a RedisA2A2026SecurePass --no-auth-warning llen successbrian:outbox)
echo "Queue: $SIZE1 -> $SIZE2 (delta: $((SIZE1-SIZE2)))"
# expect: positive delta; ~10/min for 1 msg/sec TG rate limit
```

## Ad-hoc verification script (what was used in this session)

Loaded the live svc into an isolated namespace, called `fmt()` with 6 payload shapes, and cross-checked the running systemd service. All 9 checks passed:

1. svc parses cleanly (AST)
2. `fmt()` and `TG_MAX=4096` load from the modified file
3. 8,000-char logbeagle payload → 3,912 chars + `_(truncated)_` marker
4. Short payload (50 chars) untouched, marker absent
5. 3,896-char text (just under limit) → 3,946 chars, no truncation
6. 4,096-char text (over limit) → 3,912 chars, truncated
7. Oversized body with `urls=[...]` branch still fits budget
8. Live journal last 2 min: 21 Delivered, **0 HTTP 400**
9. Live Redis queue draining: 12,630 → 12,574 (visible shrinkage)

There is no canonical test suite for `successbrian-svc` (no tests/lint/build config exists for the script). These are ad-hoc checks; the proof points are (a) the function behaves correctly across 6 input shapes, (b) the live systemd unit is consuming the queue without any HTTP 400 errors, and (c) the queue size is shrinking in real time.

## Bulk-prune stuck items (only after Brian approves)

The fix above only stops new items from getting stuck. The 12,600 items already in the queue from Jul-Aug will still drain at TG rate limit (~1 msg/sec/chat, so 3.5 hours of flood). For genuinely-stale items (>24h old), the right move is prune:

```python
import json, redis
r = redis.Redis(host="127.0.0.1", port=6379, password="RedisA2A2026SecurePass", decode_responses=True)
from datetime import datetime, timezone, timedelta
cutoff = (datetime.now(timezone.utc) - timedelta(hours=24)).isoformat()
removed = 0
while True:
    raw = r.lindex("successbrian:outbox", -1)  # oldest (right end of LPUSH list)
    if not raw: break
    try:
        ts = json.loads(raw).get("ts", "")
        if ts and ts < cutoff:
            r.rpop("successbrian:outbox")
            removed += 1
        else:
            break  # list is sorted-ish; once we hit a fresh one, stop
    except Exception:
        r.rpop("successbrian:outbox")
        removed += 1
print(f"Pruned {removed} stale items")
```

Decision belongs to Brian — push as priority=3 question with `PRUNE` / `DRAIN` / `N items keep` reply options.

## Related skills / pointers

- `altair-telegram-bridge` SKILL.md — main skill; this file is a deep-dive
- `infrastructure-triage` — covers queue backlogs as a class; this is one specific instance
- `redis-a2a-integration` — describes the successbrian:outbox flow that feeds the buggy svc
