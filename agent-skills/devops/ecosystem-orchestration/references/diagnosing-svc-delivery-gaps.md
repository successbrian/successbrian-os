# Diagnosing Delivery Gaps — "Why isn't this reaching Brian?"

The ecosystem has multiple output channels. When Brian says "I'm not getting reports," trace the delivery chain.

## The Delivery Pipeline

```
Agent output (dream/cycle/huddle)
  → write to PostgreSQL (altair.agent_dreams, altair.shift_briefing_logs, etc.)
  → if Hermes cron job: output goes to deliver= destination
  → if script pushes to Redis: successbrian:outbox → successbrian-svc daemon → Telegram
```

## Five Failure Signatures

### 1. "I never saw the hourly analysis"

**Check:** `altair-hourly-analysis` cron job in `profiles/altair/cron/jobs.json`

**Most likely cause (Jul 20):** `model: None, provider: None` — the Hermes scheduler can't run the job. It was never eligible, so `last_status: None` and `next_run_at` stuck in the past.

**Fix:** Set `model` and `provider` in the job entry, then reset `next_run_at` and `last_status = None`.

### 2. "Dreams run but I don't see their output"

**Check:** `deliver` field on the cron job entry

**Most likely cause:** `deliver: 'local'` — output goes to the session log file on disk, not to Telegram.

**Fix:** Change `deliver` to `'origin'` (sends to the cron job's origin session) or have the dream agent push results to the Redis queue.

**Better fix (systemic):** All dream cycles write to `altair.agent_dreams` in PostgreSQL. Build a morning digest script that queries this table and pushes highlights to `successbrian:outbox`.

### 3. "Messages queue up but Telegram doesn't get them"

**Check:** `successbrian-svc` process is running

```bash
ps aux | grep successbrian-svc | grep -v grep
```

**Most likely cause (Jul 20):** The svc process was running an old binary from Jul 17. It only delivered messages from `meghan` agent — messages from `altair` sat in the Redis queue unprocessed.

**Fix:** Restart the svc:
```bash
pkill -f successbrian-svc
nohup python3 /home/successbrian/.local/bin/successbrian-svc > /tmp/successbrian-svc.log 2>&1 &
```

**Verification:** 
```bash
tail -f /tmp/successbrian-svc.log  # look for "Delivered altair"
```

### 4. "Systemd service won't start"

**Most likely cause:** `Type=simple` in the service unit — `systemctl start` blocks until the binary exits (which it never does).

**Fix:** The binary IS running even if systemctl hangs. Check with `ps aux`. Or switch to `Type=idle` or run via nohup instead.

### 5. "Everything runs locally — nothing reaches Telegram"

**Systemic issue (Jul 20):** Every single cron job has `deliver=local`. This means the entire ecosystem writes to PostgreSQL and dies silently. Brian gets zero reports.

**Full fix requires:**
1. Fix the hourly analysis cron (set model/provider) — pushes to Redis → Telegram
2. Build a morning digest job — queries dreams, pushes highlights to Redis
3. Change dream cycle output to ALSO push key metrics to Redis (not just DB)
4. For saturday prep/summit outputs — same pattern, push to Redis

## The Redis → Telegram Delivery Test

```python
import redis, json
r = redis.Redis(host='127.0.0.1', password='RedisA2A2026SecurePass', decode_responses=True)
r.lpush('successbrian:outbox', json.dumps({
    'from': 'altair',
    'text': 'test message',
    'priority': 2,
    'urls': []
}))
```

Wait 5 seconds, check `/tmp/successbrian-svc.log` for "Delivered altair". If it doesn't appear, the svc needs restarting.
