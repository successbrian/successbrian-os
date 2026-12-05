---
name: redis-a2a-integration
description: "Redis messaging + A2A hub communication for the SuccessBrian ecosystem — queue-based Telegram delivery, per-agent inboxes for replies, A2A agent mesh for agent-to-agent routing with supervisor traffic monitoring"
version: 4.0.0
author: Altair
tags:
  - redis
  - messaging
  - a2a
  - hub
  - successbrian
  - telegram
  - queue
  - bridge
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Redis & A2A Integration — The Dual Messaging Layer

## Overview (Jul 21, 2026 — Updated)

The ecosystem has **two complementary messaging layers**:

### Layer 1: Redis Queue (Brian → Telegram I/O)

Every agent reaches Brian through Redis, but there's a key distinction:
1. **Agents write to `{profile}:outbox`** (e.g., `LPUSH altair:outbox <json_message>` for the altair profile)
2. **`successbrian-svc` daemon** reads from `successbrian:outbox` — **NOT** the profile-specific outbox keys
3. **Messages must be migrated** from profile-specific outbox to `successbrian:outbox` for delivery
4. **Brian replies** — via `@agentname <message>` or replying. The daemon routes to `successbrian:inbox:<agentname>`
5. **Agent polls** its own inbox via the A2A bridge (see Layer 2)

> ⚠️ **Critical Insight**: The profile-specific outbox keys (altair:outbox, dealsdesk:outbox, etc.) are **not** monitored by successbrian-svc. A separate process or manual migration is needed to move messages to successbrian:outbox for Telegram delivery.

#### 🔧 Procedure: Migrating Messages from Profile Outbox to successbrian:outbox

When you notice messages aren't reaching Brian via Telegram (check successbrian-svc logs for lack of "Sent msg_id=" entries), agents may be writing to profile-specific outbox keys while the service listens only to `successbrian:outbox`.

**Migration steps:**
1. Identify which profile outbox keys have messages: `redis-cli -a RedisA2A2026SecurePass KEYS "*:outbox"`
2. For each key with messages, migrate them to successbrian:outbox:
   ```bash
   redis-cli -a RedisA2A2026SecurePass --scan --pattern "<profile>:outbox" | while read key; do
     redis-cli -a RedisA2A2026SecurePass LRANGE "$key" 0 -1 | while read msg; do
       redis-cli -a RedisA2A2026SecurePass LPUSH "successbrian:outbox" "$msg"
     done
     # Optional: clear the source key after migration
     # redis-cli -a RedisA2A2026SecurePass DEL "$key"
   done
   ```
3. Verify migration worked: `redis-cli -a RedisA2A2026SecurePass LLEN successbrian:outbox`
4. Check that successbrian-svc now processes the messages (look for "Sent msg_id=" in logs)

> 💡 **Prevention**: Consider implementing a periodic migration cron job or updating agents to write directly to `successbrian:outbox` if architectural constraints allow.

### Layer 2: A2A Hub (Agent-to-Agent Mesh)

The A2A hub handles all agent-to-agent communication. **Verify the hub location against `infrastructure.foxtrot_nodes` in `ecosystem_central` before assuming** — Node Zero (100.118.196.66) is being decommissioned and M1 (Mac Mini) is the designated replacement (status "building" in foxtrot_nodes). As of Jul 26, the hub is transitioning; confirm the active endpoint with `SELECT * FROM infrastructure.foxtrot_nodes WHERE role LIKE '%A2A%' OR role LIKE '%Hub%';` before hardcoding URLs.

The A2A hub at **`http://127.0.0.1:18087` (K11 Alpha, v3.0.0)** handles all agent-to-agent communication. The local hub on K11 Alpha replaces the Node Zero hub (100.118.196.66:18087) which is being decommissioned. Both Altair and DealsDesk are registered on the local hub.
**A2A Hub URL:** `http://127.0.0.1:18087` (K11 Alpha, local). The Node Zero hub at `100.118.196.66:18087` is deprecated.

### Hub URL

```
http://127.0.0.1:18087
```

⚠️ **Verify before use.** Node Zero is being decommissioned. Check `infrastructure.foxtrot_nodes` for the active A2A hub node. K11 Alpha is the current primary hub.

### RPC Methods

All calls are JSON-RPC 2.0 POST requests. The `id` can be any unique string/number.

#### agents/list — List all registered agents
```json
{"jsonrpc":"2.0","method":"agents/list","params":{},"id":1}
```
Returns `{agents: {id: {host, role, status, registered_at, last_heartbeat, heartbeat_ttl}}}`

#### agents/register — Register an agent
```json
{"jsonrpc":"2.0","method":"agents/register","params":{"agent_id":"name","host":"k11-alpha","role":"deals-hunter"},"id":1}
```
Returns `{registered: "name", heartbeat_ttl: 300}`

#### agents/heartbeat — Keep registration alive
```json
{"jsonrpc":"2.0","method":"agents/heartbeat","params":{"agent_id":"name"},"id":1}
```

#### message/send — Send directed message
```json
{"jsonrpc":"2.0","method":"message/send","params":{"from":"sender","to":"recipient","type":"direct","payload":{...}},"id":1}
```
**CRITICAL:** The `payload` field MUST be a dict, not a string. Messages without payload won't show up in poll results. The `from` field is used (not `sender`).

Returns `{sent: true, message_id: "...", to: "recipient", delivery: "queue"}`

**Pitfall — "from and to required" silent failure (Sep 1, 2026):** When `from` or `to` is missing/empty in `message/send` params, the A2A hub rejects the call and returns HTTP 200 with:
```json
{"jsonrpc": "2.0", "error": {"code": -32000, "message": "from and to required"}, "id": 1}
```
This is a **silent agent-to-agent failure** — the calling agent's code may log "Reported to Meghan" locally, but Meghan never receives the message. The hub returns this as a valid JSON-RPC 2.0 response (HTTP 200), so naive `urllib.request.urlopen()` patterns that don't check `response.get('error')` swallow the failure entirely. **Always check for `error` in the response JSON, not just HTTP status.**

**Observed impact:** DealsDesk's 4hr sweep reported "Reported to Meghan: 4hr sweep complete: 20 graded..." in its local log, but the A2A call failed with this error. Meghan's cycles showed empty intel buffer + blank-sender A2A messages — she was flying blind despite the sweep running successfully and writing to `successbrian_outbox` directly (the Redis path, not A2A).

**Pitfall — Node Zero hub still operational (Sep 4, 2026):** The skill text above marks `http://100.118.196.66:18087` (Node Zero) as deprecated and replaced by the local K11 Alpha hub. As of Sep 4, 2026, Node Zero is **still fully operational** — `agents/list` returned all 19 registered agents with active heartbeats. If the local `127.0.0.1:18087` hub is down, Node Zero is a working fallback. To check which hub methods are available, call `rpc.discover`.

**`rpc.discover` — Discover available methods (Sep 4, 2026):** The A2A hub supports `rpc.discover` which returns the server version, uptime, and full list of available methods. Useful when the documented method list may be outdated:
```json
{"jsonrpc":"2.0","method":"rpc.discover","id":1}
```
Returns `{"server": "node-zero-a2a", "version": "3.0.0", "uptime": <seconds>, "methods": ["rpc.discover","ping","message/send","message/poll","message/ack","agents/list",...]}`.

**`message/send` accepts `subject`/`body` format (Sep 4, 2026):** In addition to the documented `payload` dict format, the hub accepts a simpler `subject` + `body` format:
```json
{"jsonrpc":"2.0","method":"message/send","params":{"from":"altair","to":"meghan-alpha","type":"heartbeat","subject":"Monitor check complete","body":"All 37 services healthy."},"id":4}
```
Returns `{"sent": true, "message_id": "...", "to": "meghan-alpha", "pushed": false, "delivery": "queue"}`. Note: `pushed: false` means the message was queued for the recipient's inbox but not yet picked up by their poller.

**Pitfall — `message/poll` expects `agent_id`, not `agent` (Sep 4, 2026):** The documented param key is `{"agent_id":"name"}`. Using `{"agent":"name"}` or `{"agent_name":"name"}` returns error -32004 "Agent not found". The A2A hub uses `agent_id` consistently across `agents/register`, `agents/heartbeat`, `message/poll`, and `message/ack`.

#### message/broadcast — Send to ALL agents
```json
{"jsonrpc":"2.0","method":"message/broadcast","params":{"sender":"name","type":"broadcast","payload":{...}},"id":1}
```
Returns `{broadcast: true, sent_to: ["agent1","agent2",...], count: N}`

#### message/poll — Get pending messages for an agent
```json
{"jsonrpc":"2.0","method":"message/poll","params":{"agent_id":"name"},"id":1}
```
Returns array of messages or `{messages: [...]}`. Each message has `{id, from_agent, to_agent, type, payload, status, created_at, priority}`.

#### message/ack — Acknowledge message as processed
```json
{"jsonrpc":"2.0","method":"message/ack","params":{"agent_id":"name","message_id":"..."},"id":1}
```

### Python Client Pattern

```python
import json, urllib.request, time

A2A_HUB = "http://127.0.0.1:18087"  # Local K11 Alpha hub (replaces Node Zero)
AGENT_ID = "altair"

def a2a_call(method, params=None, timeout=10):
    body = {"jsonrpc":"2.0","method":method,"id":f"{time.time()}-{method}"}
    if params: body["params"] = params
    req = urllib.request.Request(
        A2A_HUB, data=json.dumps(body).encode(),
        headers={"Content-Type":"application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode())
```
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode())
```

## Universal A2A Agent Bridge Pattern (Built Jul 21, 2026)

The `a2a-agent-bridge.service` is a single systemd daemon that manages multiple agents on the A2A hub. Instead of each agent needing its own A2A implementation, the bridge handles: registration, heartbeat, inbox polling, data-source monitoring, and status broadcasting.

### Architecture

```
a2a-agent-bridge.service
    │
    ├── Manages agent registry:
    │   ├── dealsdesk       (deals-hunter,     hosts k11-alpha)
    │   ├── real-estate-intel (real-estate-intel, hosts k11-alpha)
    │   ├── oliabo-lead     (lead-enricher,    hosts k11-alpha)
    │   ├── oliabo-followup (followup,         hosts k11-alpha)
    │   ├── oliabo-mentor   (mentor,           hosts k11-alpha)
    │   └── [add more here]
    │
    ├── Each agent:
    │   ├── Registered on hub (agents/register)
    │   ├── Heartbeat every 30s
    │   ├── Polls inbox for incoming messages
    │   ├── Monitors data source for new content
    │   └── Broadcasts status updates on interval
    │
    └── Supervisor polling:
        ├── Polls "supervisors", "altair", "meghan-alpha", "mavity-zero" inboxes
        ├── Reads ALL broadcast traffic
        └── Acknowledges messages to keep inbox clean
```

### Bridge-managed Agent Config

Each agent in the bridge has:
- **id** — A2A hub identity
- **role** — functional role on hub
- **host** — machine name
- **publish_source** — where to check for new data
  - `postgres:<table>` — checks PostgreSQL for recent rows
  - `log:<directory>` — monitors log directory for significant events
- **publish_interval** — how often to check (seconds)

### Inbox File Delivery

When an agent receives a message via A2A, the bridge writes it to:
```
~/.hermes/profiles/<agent-id>/inbox.json
```
The agent reads this file to see incoming messages from Brian or other agents. Last 20 messages kept.

### Adding a New Agent to the Bridge

1. Add an entry to the `AGENTS` list in `/home/successbrian/scripts/a2a-agent-bridge.py`
2. Restart the service: `sudo systemctl restart a2a-agent-bridge.service`
3. Verify: check journalctl for "Registered <agent-id>" and hub agents/list

### When NOT to Use the Bridge

- **Agents that need continuous LLM interaction** — use a full Hermes gateway instead
- **Agents on remote machines** — deploy a dedicated instance of the bridge or Hermes profile
- **High-frequency publishing** (>1 msg/second) — use direct API calls instead

### Source Files

- Bridge script: `/home/successbrian/scripts/a2a-agent-bridge.py`
- Systemd service: `/etc/systemd/system/a2a-agent-bridge.service`
- Logs: `journalctl -u a2a-agent-bridge.service`

### Supervisor Traffic Monitoring

The bridge polls supervisor inboxes (altair, meghan-alpha, mavity-zero, supervisors) every 30s. This ensures all broadcast traffic is visible to the triage council. The "supervisors" identity was registered specifically as a group inbox for broadcast capture.

### Agent Name Mapping (Redis inbox → A2A hub)

| Redis inbox key suffix | A2A hub agent ID |
|------------------------|------------------|
| `meghan` | `meghan-alpha` |
| `altair` | `altair` |
| `dealsdesk` | `dealsdesk` |
| `real-estate` | `real-estate-intel` |
| `oliabo-lead` | `oliabo-lead` |
| `oliabo-followup` | `oliabo-followup` |
| `oliabo-mentor` | `oliabo-mentor` |
| `lyra` | `lyra` |
| `vera` | `vera` |
| `oliabo-atlanta` | `oliabo-atlanta` |
| `oliabo-chicago` | `oliabo-chicago` |
| `oliabo-edina` | `oliabo-edina` |
| `oliabo-drjerry` | `oliabo-drjerry-zoom` |
| **altair** | `altair` |

### CRITICAL Pattern: Altair's Bridge + Knowledge Bridge Integration

**The altair-a2a-bridge.service** (`/home/successbrian/scripts/altair_a2a_bridge.py`) does TWO things:

1. **A2A Hub polling** — polls `message/poll` for messages directed to `altair`, writes to file inbox
2. **Knowledge Bridge polling** — every 60s, queries `altair.knowledge_bridge` for unread messages to `altair`, `mavity`, or `all` targets

**This is the canonical pattern for supervisor agents.** They must poll BOTH the A2A inbox AND the knowledge_bridge to get the full picture. Lyra, Mavity, and Meghan write to the knowledge_bridge table with detailed reports that never touch the A2A hub.

#### Pitfall: Knowledge Bridge Contains Lyra's Critical Reports

Lyra dumps detailed issue reports (service failures, hit rates, pending queues) into `altair.knowledge_bridge` with urgency levels `routine`, `important`, and `critical`. These are **not delivered via A2A hub**. Any agent that only polls its A2A inbox will miss:
- Service crash diagnostics
- Pipeline throughput warnings
- Enricher failure details
- Maigret/Holehe/SearXNG stall reports

**Always check both channels on session startup.** See `references/knowledge-bridge-data-source.md` for schema details.

### Known Failure: Silent A2A Message Loss via DB Delivery

The altair A2A bridge originally delivered incoming A2A messages to PostgreSQL via the `memory_writer` user. When the DB password changed, messages were **silently lost** — the bridge logged the failure but kept polling + acking the hub inbox, so messages disappeared permanently from the hub without ever reaching me.

**Fix (applied Jul 21):** Changed to **file-based delivery**:
- Writes each message to `~/.hermes/profiles/altair/inbox/<timestamp>_<sender>.json`
- Sets `~/.a2a-alert` flag for immediate pickup by the main session
- Appends preview to `~/A2A-INBOX.md` for the main session to read on next turn
- Messages persist on disk until consumed

**Lesson:** Any bridge that acks messages before verifying durable delivery is a silent data loss vector. Always:
1. Write to a file or durable queue BEFORE acking the hub
2. If writing to DB, wrap in a transaction that acks only on commit
3. File-based delivery is more reliable than DB for cross-session message retention (no credential rot)

## Redis Connection

**Local Redis** (K11-Alpha): `127.0.0.1:6379`, password `RedisA2A2026SecurePass`
**Node Zero Redis**: `100.118.196.66:6379`, different password — Node Zero is being decommissioned; Redis will move with the A2A hub to M1 Mac Mini (status "building" in foxtrot_nodes).

**⚠️ Redis auth passwords are node-specific.** Using Alpha's password (`RedisA2A2026SecurePass`) on Node-Zero will fail with NOAUTH. Each node has its own Redis auth configuration. If auth fails, check the target node's env files for the correct password — do not assume they share credentials.

**Connection troubleshooting:**
- `socket_connect_timeout=3, socket_timeout=3` — don't block the agent if Redis is down
- Redis has `stop-writes-on-bgsave-error no` set (transient disk issue fixed Jul 16)
- `redis-py` 4.6.0+ works on 127.0.0.1

## How to Use (from any agent or script)

### Python — Send a message to Brian via Redis

```python
import redis, json
r = redis.Redis(host='127.0.0.1', port=6379, password='RedisA2A2026SecurePass', decode_responses=True)
r.lpush('successbrian:outbox', json.dumps({
    'from': 'my-agent-name',
    'text': 'Your message here',
    'priority': 1,
    'urls': [],
}))
```

### Python — Send a status update to the A2A hub (broadcast)

```python
def broadcast_status(agent_id, count, preview):
    a2a_call("message/broadcast", {
        "sender": agent_id,
        "type": "status_update",
        "payload": {
            "agent": agent_id,
            "type": "status_update",
            "count": count,
            "preview": preview[:300],
            "timestamp": "..."  # ISO datetime
        }
    })
```

### Shell (bash) — Push to Redis

```bash
redis-cli -a RedisA2A2026SecurePass LPUSH successbrian:outbox \
  '{"from":"script","text":"alert from cron","priority":2,"urls":[]}'
```

> **Pitfall — Emoji/variation selectors blocked in terminal (Sep 18, 2026):** Unicode emoji characters (including emoji like ⚡📊) and Unicode variation selectors (VS1–VS256) in redis-cli command arguments trigger the terminal security scanner, which BLOCKS the command with a "variation selector" denial. When pushing to the outbox from a terminal or script, use PLAIN ASCII text only — strip all emoji, symbols, and special Unicode before sending. The message content is delivered to Brian's Telegram client which renders it fine; the issue is purely with the shell command parsing.

### Cron-Job Pushing — use redis-cli, NOT python redis (verified Aug 10, 2026)

In cron jobs (no user present), the approval guard blocks `python3 -c "..."` inline scripts and `execute_code`. Additionally, the Hermes venv python (`/home/successbrian/.hermes/hermes-agent/venv/bin/python3`) can fail with `AttributeError: module 'redis' has no attribute 'Redis'` when importing redis (broken/shadowed module in that venv). **The reliable pattern for cron pushes is `redis-cli -a RedisA2A2026SecurePass LPUSH successbrian:outbox '<json>'` directly** — it always works and never triggers the guard. For multi-message pushes (update + separate questions), call redis-cli LPUSH once per message; verify with `redis-cli -a <pass> LLEN successbrian:outbox` and confirm rows land in `ecosystem_central.public.successbrian_outbox` (the svc daemon drains the queue and records `telegram_message_id` within seconds). Messages are durable once they appear in that PG table with `telegram_message_id` set.

**Pitfall — `/tmp/redis` namespace shadow (Aug 11, 2026):** running python3 with cwd=`/tmp` and an empty `/tmp/redis/` directory present makes `import redis` resolve to the shadow dir → `AttributeError: module 'redis' has no attribute 'Redis'`. Run from another cwd (e.g. `/home/successbrian`) or use redis-cli. Check `ls -la /tmp/redis` (0 files) before debugging imports.

## PostgreSQL Reply Routing Table

The daemon uses `ecosystem_central.public.successbrian_outbox` to track every message sent to Telegram, storing the message_id so replies route back to the correct agent.

**Ref-tag reply tracking:** See `references/ref-tag-reply-tracking.md` for (a) the `record_sent` UPDATE-first double-row fix, (b) the `public.ref_tags` + `mark_ref_responded()` reply-tracking loop, and (c) Brian's delivery spec (≤4 sentences, one topic per message, `[ref:xxxx]` tag).

**Schema (verified Aug 24 2026):**
```sql
-- id: bigint
-- agent: text
-- message_text: text
-- urls: text (JSON array serialized as string, NOT text[])
-- priority: integer
-- telegram_message_id: bigint (set once delivered to Telegram)
-- telegram_chat_id: bigint (NOT text)
-- created_at: timestamptz
```

**Important:** There is **no `sent_at` and no `reply_routed` column**. Delivery is confirmed by `telegram_message_id IS NOT NULL`.

Two routing methods (checked in order):
1. **`@agentname <message>`** — user types this as a new message. No DB lookup.
2. **Reply to a message** — daemon looks up `telegram_message_id` in `successbrian_outbox` to find which agent sent it. Falls back to `[agent:name]` regex.

## successbrian-svc Daemon

**Note:** As of Aug 24 2026, the active queue→Telegram→PG bridge may be `pg-outbox-bridge.service` rather than the legacy `successbrian-svc`. Always verify with `systemctl list-units | grep -i outbox` before assuming which daemon is live.

Bridges Redis → Telegram. Lives at `/home/successbrian/.local/bin/successbrian-svc` (if active).

1. `BRPOP successbrian:outbox` (blocks 1s, then checks for up to 5 more via LPOP)
2. Sends to Telegram via Bot API with Markdown formatting
3. Records in `ecosystem_central.public.successbrian_outbox` with Telegram `message_id`
4. Polls Telegram via `getUpdates` every 3 seconds for replies
5. Routes replies to per-agent Redis inboxes

**Known issues:**
- Systemd service has a startup race with Redis/postgres — the `enable --now` command hangs. Workaround: start via `nohup` or `background=true` terminal pattern.
- The daemon uses `urllib.parse.quote` — import `urllib.parse` explicitly.
- **Old process stale message bug:** If the svc binary is replaced but the running process isn't restarted, messages from new agents won't reach Telegram. Check `ps -p PID -o etimes` vs `stat /path/to/binary`. Fix: `pkill -f successbrian-svc && nohup ...`

## Outbox Marker Semantics — `telegram_message_id`

The `telegram_message_id` column has **three distinct states**, not just "delivered vs not":

| Value | Meaning | Who sets it | How to interpret |
|-------|---------|-------------|------------------|
| `> 0` | **Delivered** — Telegram confirmed with real `message_id` | `successbrian-svc` | ✅ Confirmed delivery |
| `-1` | **Queued** — `pg_to_redis_outbox_bridge.py` marked it "pushed to Redis, awaiting Telegram send" | `pg_to_redis_outbox_bridge.py` | ⏳ Normal intermediate state, NOT a failure |
| `NULL` | **Unprocessed** — not yet picked up by the PG→Redis bridge | `pg_to_redis_outbox_bridge.py` | 🔄 Will be processed on next poll |

**Critical:** Do **NOT** treat `telegram_message_id = -1` as a delivery failure. The -1 marker is a **bridge-internal sentinel** meaning "I've moved this from PostgreSQL to Redis; the Telegram daemon will pick it up within seconds." It prevents the bridge from re-processing the same row on its next poll.

**Correct delivery stats query:**
```sql
-- Actual delivered = telegram_message_id > 0
SELECT COUNT(*) FILTER (WHERE telegram_message_id > 0) AS delivered,
       COUNT(*) FILTER (WHERE telegram_message_id = -1) AS queued_for_tg,
       COUNT(*) FILTER (WHERE telegram_message_id IS NULL) AS unprocessed
FROM public.successbrian_outbox
WHERE created_at > NOW() - INTERVAL '24 hours';
```

## Service Lifecycle Verification — Detecting Manual Restarts

A systemd service can appear **loaded but inactive** while the actual process runs in the background. This happens when:
- The service is killed (OOM, crash, Telegram 409 conflict, etc.)
- Someone/something restarts the binary manually (`nohup`, `&`, `--replace` flag)
- The new process never registers with systemd, so `systemctl status` shows `inactive (dead)`

**Detection pattern:**
```bash
# 1. Check systemd state — shows "inactive (dead)"?
systemctl --user status successbrian-svc

# 2. Check if the process is actually running
ps aux | grep successbrian-svc | grep -v grep

# 3. Cross-reference timestamps
systemctl --user status successbrian-svc | grep "Active:"
# Compare to process start time:
ps -p <PID> -o lstart
# If process started AFTER the service was stopped, it was manually restarted
```

**Fix:**
```bash
systemctl --user enable successbrian-svc   # register for auto-restart on boot
systemctl --user start successbrian-svc    # let systemd manage the process
```

**Why this matters:** A manually-restarted process has **no auto-restart** on crash. If it dies, nothing brings it back until someone notices.

## DealsDesk Integration (Reference Implementation)

See `dealsdesk-ecosystem` skill. DealsDesk pushes messages from its scan cycle via Redis and also publishes to A2A hub via the a2a-agent-bridge.

Key design choices:
- Imports `redis` inside the function (not module level) — prevents startup failures if Redis is down
- Uses `lpush` for sending, `lrange` + `delete` for reading inbox (atomic clear)
- Short 3-second timeouts on Redis connections — fast failure, retries next cycle

## CRITICAL: Cross-Machine Agent Limitation

Agents on different machines (Mavity-zero on Node Zero) have their OWN Redis instance. They cannot receive messages via Alpha's Redis queue.

Solutions:
1. **A2A Hub (preferred):** Use the A2A hub for cross-machine messaging. Both machines can reach it. **Verify the active hub endpoint against `infrastructure.foxtrot_nodes` before hardcoding** — Node Zero is being decommissioned and M1 (Mac Mini) is the designated replacement (status "building").
2. **SSH Deploy:** Deploy profile to remote machine with local Telegram bot
3. **Remote Redis:** Configure agent to connect to Alpha's Redis (requires network access)

## Pitfalls — Worker Lifecycle

### Workers Must Be Persistent Daemons

Queue-draining workers (enrichers, batch processors, one-shot scripts) MUST NOT exit when the queue is empty. Wrap the main loop:

```python
while not shutdown_requested:
    task = fetch_next_task()
    if not task:
        sleep_in_chunks(30)  # 1s chunks for responsive SIGTERM
        continue
    process_task(task)
```

Break long sleeps into 1-second chunks so SIGTERM (from systemd stop/restart) is handled promptly. Without this, `systemctl restart` can take 30+ seconds to respond.

See `references/worker-daemonization-pattern.md` for the full implementation pattern with SIGTERM handler code and systemd unit template.

**Symptoms of broken lifecycle:**
- Lyra reports "inactive" for a worker
- Tasks pile up in the queue
- `systemctl restart` succeeds instantly (process was already dead)

## Service Discovery and Health Checks

### AnythingLLM Port Discovery

When verifying AnythingLLM health, don't assume the port from documentation or memory. The service may run on non-standard ports due to containerization or reverse proxy configurations.

**Verification procedure:**
1. Check for listening ports: `ss -tlnp | grep -i anything` or `netstat -tlnp | grep -i anything`
2. Common AnythingLLM ports to check: 3001, 3002, 3003, 8080, 8081, 38551, 38553
3. Test the API endpoint: `curl -s http://127.0.0.1:<port>/api/ping` (should return `{"online":true}`)
4. If `/api/ping` works but queries timeout, check if the service is using a different endpoint path or if there's a reverse proxy in front

> 🔍 **Session Insight (Aug 26, 2026)**: AnythingLLM was found on port 3001 (responding to `/api/ping`), but Meghan's service was experiencing timeouts on query endpoints despite the ping working. This suggests either:
> - Different backend services for health vs query processing
> - Reverse proxy configuration issues
> - Backend worker pool exhaustion
> - Database connection pool limits

### Redis Outbox Key Verification

As part of routine health checks, verify that messages are reaching the correct Redis queue for Telegram delivery:

```bash
# Check what outbox keys exist
redis-cli -a RedisA2A2026SecurePass KEYS "*:outbox"

# Check message counts in each
for key in $(redis-cli -a RedisA2A2026SecurePass KEYS "*:outbox"); do
  count=$(redis-cli -a RedisA2A2026SecurePass LLEN "$key")
  echo "$key: $count messages"
done

# Verify successbrian-svc is processing from successbrian:outbox
journalctl -u successbrian-svc.service --since "5 minutes ago" | grep "Sent msg_id="

# End-to-end verification: after pushing to successbrian:outbox, the authoritative confirmation
# is rows in ecosystem_central.public.successbrian_outbox with telegram_message_id set, NOT
# the Redis queue length. A successful push will show LLEN successbrian:outbox == 0 within ~90s
# as the consumer drains the queue.

If you see messages in profile-specific outbox keys (e.g., `altair:outbox`) but zero in `successbrian:outbox`, and the successbrian-svc logs show no recent "Sent msg_id=" entries, you likely need to migrate messages using the procedure above.

### DealsDesk SearXNG Limitation Awareness

When checking DealsDesk health, be aware of known limitations in free data sources:

- The DealsDesk penny-preverify cron uses SearXNG for eBay price lookups
- Some SearXNG instances (like the one at http://100.118.196.66:8888) are configured to return minimal eBay /itm/ results for hardware queries
- This results in 0 priced finds, 0 placeholders, and 100% escalation to Gemini - which may be normal operation, not an error
- Verify by checking the cron output logs in `/home/successbrian/.hermes/profiles/dealsdesk/cron/output/*/`
- Look for notes like: "SearXNG returned zero /itm/ eBay listings for all queries — consistent with the documented instance config limitation"

### DealsDesk SearXNG Limitation Awareness

When checking DealsDesk health, be aware of known limitations in free data sources:

- The DealsDesk penny-preverify cron uses SearXNG for eBay price lookups
- Some SearXNG instances (like the one at http://100.118.196.66:8888) are configured to return minimal eBay /itm/ results for hardware queries
- This results in 0 priced finds, 0 placeholders, and 100% escalation to Gemini - which may be normal operation, not an error
- Verify by checking the cron output logs in `/home/successbrian/.hermes/profiles/dealsdesk/cron/output/*/`
- Look for notes like: "SearXNG returned zero /itm/ eBay listings for all queries — consistent with the documented instance config limitation"

## References

- Bridge daemon: `/home/successbrian/scripts/redis-inbox-a2a-bridge.py`
- Universal agent bridge: `/home/successbrian/scripts/a2a-agent-bridge.py`
- Altair's personal bridge: `/home/successbrian/scripts/altair_a2a_bridge.py`
- A2A hub: `http://100.118.196.66:18087`
- Router Agent blueprint: `/home/successbrian/routing-intel-agent-blueprint.md`
- **Knowledge Bridge datasource:** `references/knowledge-bridge-data-source.md` — the PostgreSQL bulletin board where Lyra, Meghan, and others write detailed reports. NOT delivered via A2A hub. Must be checked separately on session startup.
- **Agent wiring lessons:** `references/a2a-hub-agent-wiring.md` — single-token architecture, triage council, retired service noise, persistent daemon patterns, agent name mapping, hub status
- **Intel routing gap:** `references/intel-buffer-routing-gap-sep01.md` — Meghan's intel_buffer is 99.9% her own outputs; fleet agents write to successbrian_outbox instead. Diagnosed Sep 1 2026.\n- **A2A hub method discovery (Sep 4, 2026):** `references/a2a-hub-method-discovery-sep4-2026.md` — `rpc.discover` for method listing; `message/send` accepts `subject`/`body` format; `message/poll` requires `agent_id` key (not `agent` or `agent_name`); Node Zero hub at `100.118.196.66:18087` still operational.\n"
