# Redis Elimination — A2A as Replacement (Aug 10, 2026)

## What We Dropped

Redis was running three services on K11-Alpha:
- `redis-server.service` — standalone Redis on :6379 with auth
- `redis-bridge.service` — Altair↔DealsDesk Pub/Sub bridge
- `redis-inbox-a2a-bridge.py` — Redis inbox → A2A forwarding

## Why A2A Replaces It

A2A already does everything Redis was doing:
- Message send/receive → `message/send` RPC
- Queueing → built-in per-agent inbox
- Delivery → agents poll on heartbeat
- Persistence → messages persist until delivered

## Removal Steps

```bash
# Stop and disable
sudo systemctl stop redis-bridge.service redis-server.service
sudo systemctl disable redis-bridge.service redis-server.service

# Kill lingering processes
sudo pkill -f redis-inbox-a2a-bridge.py

# Clean up unit files
sudo rm /etc/systemd/system/redis-bridge.service
sudo rm /etc/systemd/system/redis-inbox-a2a-bridge.service
sudo rm /etc/systemd/system/multi-user.target.wants/redis-inbox-a2a-bridge.service
sudo systemctl daemon-reload

# Verify empty port
ss -tlnp | grep 6379  # should return nothing
```

## Verification

Send a test message directly via A2A:
```bash
curl -s -X POST "http://100.118.196.66:18087/" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"message/send","params":{"from":"altair","to":"dealsdesk","content":"Test","type":"directive"},"id":1}'
```

## Pitfall

Redis had auth enabled — `NOAUTH Authentication required` on `redis-cli INFO`. If you ever need to inspect Redis before shutdown, find the password in `/etc/redis/redis.conf` (`requirepass`) or `~/.hermes/.env` (`REDIS_PASSWORD`).
