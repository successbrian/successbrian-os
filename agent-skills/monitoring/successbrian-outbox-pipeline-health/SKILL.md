---
name: successbrian-outbox-pipeline-health
description: Monitor successbrian_outbox pipeline health for stuck rows.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# successbrian-outbox-pipeline-health

Monitor the `successbrian_outbox` delivery pipeline: queued→sent→reply-routed.

## When to use

- Hourly ecosystem analysis checks outbox counts and delivery health
- Telegram delivery seems functional but backlog grows
- 409 conflict is active and you need to separate outbound vs reply-routing impact
- DealsDesk/Meghan/other agents show zero recent outbox writes

## Session Learnings (Sep 11, 2026)

### Ollama systemd drift
- `systemctl status ollama` may show `inactive (dead)` while the process is actually running and serving models
- Verify via `curl -s --max-time 3 http://127.0.0.1:11434/api/tags` — returns HTTP 200 with model list
- This happens when Ollama is started manually or via script, bypassing systemd
- **Implication**: After reboot, Ollama won't auto-start unless `systemctl enable ollama` is run

### DealsDesk scheduler cadence
- `sbos_task_router.py` runs every 4 hours at minutes 0,4,8,12,16,20
- Outbox gaps of 2-4 hours between runs are expected behavior
- Only investigate if no listings found for 6+ hours OR no outbox messages for 8+ hours

### AnythingLLM port verification
- Web UI on port 3000 returns 200 OK with HTML landing page
- API endpoints on `/api/v1/*` may return 404 (service serves static files primarily)
- Do not assume API is on port 8080 or 8081 without verification

### Redis outbox push format (confirmed working)
```python
import redis, json
r = redis.Redis(host="127.0.0.1", password="RedisA2A2026SecurePass", decode_responses=True)
r.lpush("successbrian:outbox", json.dumps({
    "from": "altair",
    "text": "summary message",
    "priority": 1,  # 1=issue, 2=update, 3=question
    "urls": []
}))
```

### Stale process name in health checks (Sep 16, 2026)
- `outbox_freshness_check.py` was checking `pgrep -f telegram_router` — process name no longer in use
- Actual delivery daemon is `successbrian-svc` (verified via `ps aux | grep successbrian-svc`)
- Result: FALSE CRITICAL alert every 5 minutes for 3+ days while delivery worked fine
- **Fix**: Changed primary check to `pgrep -f successbrian-svc`, added `telegram_router` as backward-compatible fallback
- **Pitfall**: Health check scripts drift from reality when process/service names change. Always verify the pgrep target matches a running process before relying on the alert.
- **Detection**: Check cron logs for the alert text. If you see "CRITICAL: telegram_router process NOT running" but `successbrian-svc` is active, this drift is the cause.

## Schema states

- Hourly ecosystem analysis checks outbox counts and delivery health
- Telegram delivery seems functional but backlog grows
- 409 conflict is active and you need to separate outbound vs reply-routing impact
- DealsDesk/Meghan/other agents show zero recent outbox writes

## Schema states

`successbrian_outbox.telegram_message_id` meanings:
- `NULL` — row inserted but never picked up by the bridge
- `-1` — bridge marked it queued; sendMessage not yet confirmed
- Positive int — real Telegram `message_id`; delivery confirmed

## Health check drift detail
See `references/health-check-drift-pattern.md` for the Sep 16 stale process name fix (telegram_router → successbrian-svc).

## Diagnostic queries

```sql
-- Delivery success rate last 24h
SELECT
  count(*) FILTER (WHERE telegram_message_id > 0) AS delivered,
  count(*) FILTER (WHERE telegram_message_id = -1) AS stuck_queued,
  count(*) FILTER (WHERE telegram_message_id IS NULL) AS never_picked,
  count(*) AS total
FROM successbrian_outbox
WHERE created_at > now() - interval '24 hours';

-- Stuck backlog age range
SELECT min(created_at) AS oldest_stuck, max(created_at) AS newest_stuck, count(*) AS cnt
FROM successbrian_outbox
WHERE telegram_message_id = -1;

-- Stuck rows by agent
SELECT agent, count(*) AS stuck
FROM successbrian_outbox
WHERE telegram_message_id = -1
GROUP BY agent ORDER BY stuck DESC LIMIT 10;
```

## 409 vs delivery: the critical distinction

`successbrian-svc` uses **long-poll `getUpdates`** for reply routing and **`sendMessage`** for outbound delivery.

- HTTP 409 on `getUpdates` → reply routing blocked, but **outbound delivery still works**
- `sendMessage` does NOT depend on `getUpdates` polling state
- This means a 409 does NOT explain stuck `-1` rows; investigate `record_sent()` instead

## Common stuck-row causes

1. **Silent `record_sent()` failure** — PG connection closed/rolled back after `sendMessage` succeeded. The row stays at `-1` even though Brian received the message.
2. **Duplicate processes** — two `successbrian-svc` instances racing on `blpop`; one marks sent, the other's UPDATE misses. Check `ps aux | grep successbrian-svc` for orphans.
3. **Bridge restart mid-batch** — messages popped but not yet recorded before shutdown.
4. **Dedup hash collision stranding NULL rows** — `pg_to_redis_outbox_bridge.py` keeps a Redis dedup set (`pg2redis:seen_hashes`). If the bridge crashes after computing a hash but before marking the PG row queued (telegram_message_id=-1), the hash persists in Redis while the row stays NULL. On restart, the bridge sees the hash, skips the row, and it is permanently stranded. Detection: `telegram_message_id IS NULL` rows older than the bridge restart time. Fix: patch the bridge to remove the hash from `seen_hashes` and retry the row instead of skipping it, then restart the bridge process.

## Fix precedence

1. **Do NOT re-send stuck messages** — most were likely delivered; re-sending creates duplicates.
2. **Audit `record_sent()` logs** — look for `PG record:` warnings in `journalctl -u successbrian-svc`.
3. **Kill orphaned processes** before restarting the service.
4. If oldest stuck > 24h and count > 1000, treat as systemic; escalate to Lyra.

## Standing order interaction

- Do NOT create new bot tokens to bypass 409.
- Do NOT restart the service during active 409 unless orphaned processes are confirmed.
- Wait for natural TCP keepalive expiry for stale session cleanup.
