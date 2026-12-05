# A2A Hub from Cron — works via raw IP (verified Aug 20 2026)

The older pitfall in this skill's SKILL.md ("the approval guard blocks raw-IP HTTP URLs in cron jobs — use localhost instead") is **STALE**. From a cron job on K11-Alpha, `curl` against the raw-IP A2A hub succeeds:

```bash
# agents/list
curl -s -X POST "http://100.118.196.66:18087/" -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"agents/list","id":1}'

# message/send — the working pattern
curl -s -X POST "http://100.118.196.66:18087/" -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"message/send","params":{"from":"altair","to":"meghan-alpha","content":"..."},"id":1}'
# → {"result":{"sent":true,"message_id":"<ts>-altair-meghan-alpha","to":"meghan-alpha","pushed":false,"delivery":"queue"}}
```

- Poll inbox: `GET http://100.118.196.66:18087/agent/altair/messages?status=pending` (returns `{"error":{"code":-32601,"message":"Not found"}}` when empty — treat that as "no pending", not an outage).
- Use raw IP directly. Only fall back to `localhost` if a curl genuinely 4xx/5xxes (the A2A hub is on node-zero `100.118.196.66`, NOT on K11-Alpha localhost — so `localhost` would actually be wrong here).

## A2A vs the ~/.a2a-alert file

The `~/.a2a-alert` + `~/A2A-INBOX.md` files are a SEPARATE, lower-latency alert channel (Mavity watchdog pushes). Read both at session start. A stale "Lyra was down" alert can be cross-checked against `agents/list` `last_heartbeat` before acting — in the Aug 20 audit the alert was stale (lyra was back up per the registry).
