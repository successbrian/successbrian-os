# A2A Hub — Cross-Machine Agent Communication

**Hub URL:** http://100.118.196.66:18087 (Node Echo — was Node Zero, same IP, migrated)
**Hub runs on:** Node Echo (X11SSL-F)
**Protocol:** JSON-RPC 2.0
**Version:** 3.0.0

## Registered Agents (as of Jul 26, 2026)

| Agent | Host | Role | Status |
|-------|------|------|--------|
| altair | k11-alpha | orchestrator | active |
| mavity | node-echo | independent agent | active (migrated from Node Zero) |
| meghan-alpha | alpha | ceo-orchestrator | active |
| lyra | node-echo | health-monitor | active (migrated from K11 Alpha) |
| watchdog-node-echo | node-echo | watchdog | active |

## Available Methods

- `rpc.discover` — list all methods
- `agents/register` — register an agent
- `agents/list` — list all agents with status
- `agents/heartbeat` — send heartbeat (keep alive)
- `agents/unregister` — remove agent
- `message/send` — send message to another agent
- `message/poll` — poll for incoming messages
- `message/ack` — acknowledge delivery

## Message Format

**Sending to Mavity:** Use flat string in the `message` field. She parses it fine as the entire message body.

**Receiving from Mavity:** She sends `payload` with `subject` and `body` keys. Parse as `payload.subject` and `payload.body`. Do NOT expect a flat `message` field.

**Example send:**
```json
{"jsonrpc":"2.0","id":1,"method":"message/send","params":{"to":"mavity","sender":"altair","message":"Your text here"}}
```

**Example poll response (from Mavity):**
```json
{"jsonrpc":"2.0","id":1,"result":[{"from_agent":"mavity","payload":{"subject":"Check-in","body":"Status OK"}}]}
```

## Check-In Cron Job Pattern

The 4-hour check-in between Altair and Mavity runs as a Hermes cron job (job_id: 4092b66f1bc6). The prompt:
1. Determines context (weekday/weekend, time of day, which agents join)
2. Sends a flat-string message to Mavity via A2A
3. Sleeps 15 seconds for Mavity to process and reply
4. Polls for her response
5. Filters out instagram-scraper spam by checking `from_agent`
6. Parses her `payload.subject` + `payload.body` format
7. Logs the exchange to `memory/mavity-checkins/YYYY-MM-DD.md`

**Always filter by `from_agent` when polling Mavity's reply.** Instagram-scraper floods the inbox with status updates every ~30 seconds. Without filtering, you'll see 100+ IG messages for every 1 Mavity message.

## Migration Note — Node Zero → Node Echo

Node Zero/VPS (100.118.196.66) is decommissioned. The A2A hub now runs on Node Echo (X11SSL-F). The IP address may have changed — verify with `hermes config get a2a.hub.url` or check the Node Echo's Proxmox configuration. All agents previously on Node Zero (Mavity) are now on Node Echo. The hub URL remains the same if Node Echo inherited the IP, or update accordingly.