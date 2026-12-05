# A2A Hub — message/poll gotcha + rpc.discover (verified Aug 24 2026)

Companion to `a2a-from-cron.md`. Two facts learned while polling altair's inbox from the 6am audit cron.

## rpc.discover is the authoritative method list

When a method guess fails (e.g. you invent `message/list`), don't keep guessing — enumerate:

```bash
curl -s -X POST "http://100.118.196.66:18087/" -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"rpc.discover","id":1}'
```

Returns `result.methods` plus `agents_known` / `agents_active` / `uptime` / `server` / `version`. The full method set as of Aug 24:

```
rpc.discover, ping, message/send, message/poll, message/ack,
message/push, message/broadcast, agents/list, agents/register,
agents/status, agents/heartbeat, agents/unregister, hub/status
```

`message/list` is NOT a valid method (returns `{"code":-32601,"method":"message/list" not found}`).

## RPC `message/poll` does NOT drain altair's inbox

Both plausible param shapes fail with `{"code":-32004,"message":"Agent not found"}` even though `altair` is listed in `agents_active`:

```bash
# BOTH of these return "Agent not found":
curl -s -X POST "http://100.118.196.66:18087/" -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"message/poll","params":{"recipient":"altair"},"id":1}'
curl -s -X POST "http://100.118.196.66:18087/" -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"message/poll","params":{"agent":"altair"},"id":1}'
```

**Read altair's queue via the GET endpoint instead** (returns `{"error":{"code":-32601,"message":"Not found"}}` when empty = "no pending", not an outage):

```bash
curl -s "http://100.118.196.66:18087/agent/altair/messages?status=pending"
```

Do not burn cycles trying to make the RPC `message/poll` param shape work — it's not the way to drain the inbox.
