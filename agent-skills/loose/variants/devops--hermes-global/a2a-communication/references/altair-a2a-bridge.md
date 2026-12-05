# Altair A2A Bridge — Implementation Notes

This doc captures the production bridge script for Altair on K11-Alpha
as of 2026-06-08.

## Script Location

`/home/successbrian/.openclaw/workspace/altair-a2a-bridge.py`

## Evolution

**v1 (initial):** Sent A2A messages to Telegram via `hermes send`. Designed
for agents running in persistent gateway mode where Telegram is the primary UI.

**v2 (JSONL + flag):** Wrote to `a2a-inbox.jsonl` + `a2a-inbox.flag` in the
OpenClaw workspace. Used timestamp-based flag. Still required parsing JSON to
read messages.

**v3 (current — markdown + alert flag):** Writes human-readable markdown to
`~/A2A-INBOX.md` with a zero-byte `~/.a2a-alert` touch-file. Wired into
startup (AGENTS.md step 5), **per-turn response check** (AGENTS.md Per-Turn
A2A Check section), and HEARTBEAT.md checks. Adds ID-based deduplication to
avoid re-delivering the same message on every poll cycle.

## Correction Applied: `message/send` uses `"to"` not `"recipient"`

The hub v3.0.0 rejects field name `"recipient"` with error `-32001: "to
(agentId) required"`. Sending to `["meghan-alpha", "edina-prospector", ...]`
requires:

```python
params = {
    "sender": "altair",
    "to": "meghan-alpha",    # NOT "recipient"
    "payload": {"message": "..."}
}
```

This was discovered during the Meghan-alpha handshake session (2026-06-08)
when the first attempt using the documented `"recipient"` field failed.

## Correction Applied

The original bridge script used:
```python
subprocess.run(["hermes", "send", "-t", "telegram", msg])
```

This was replaced with local file writes for CLI mode, because:
- Telegram delivery is noise when the user interacts via CLI
- The session reads messages on startup and heartbeat, not in real-time
- External platform delivery should be opt-in, not the default

## Inbox Format

File: `~/A2A-INBOX.md` — markdown with message blocks per sender+timestamp
Alert: `~/.a2a-alert` — zero-byte touch file (existential check, no parsing)

## Startup Integration (AGENTS.md step 5)

```
1. Read SOUL.md, USER.md, memory/*.md
2. **Check ~/.a2a-alert** — if present:
   a. Read and display ~/A2A-INBOX.md content
   b. Clear both files (~/.a2a-alert, ~/A2A-INBOX.md)
```

## Heartbeat Integration (HEARTBEAT.md)

The heartbeat task includes an A2A inbox check alongside email/calendar/etc.
Same logic: check flag → display → clear.

## Cron Schedule

```
*/2 * * * * python3 /home/successbrian/.openclaw/workspace/altair-a2a-bridge.py >/dev/null 2>&1
```

## Tested Roundtrip

1. Altair sent ping to `edina-prospector` via `message/send`
2. `edina-prospector` acknowledged via `message/send` back to Altair
3. Bridge picked up the response on the next poll cycle → wrote to inbox
4. Altair read: `"Received and logged: Altair here on K11-Alpha. A2A link test — you reading me?"`

## Registered Agents on Hub (as of 2026-06-08)

- **37 total registered** across all nodes
- **4 active** (recent heartbeat): altair, edina-prospector, vera, watchdog-node-zero
- Rest are dormant/no recent heartbeat

## Key Design Decisions

1. **Markdown > JSONL** — The inbox is meant to be read by both agent and user.
   Markdown is legible raw; JSONL requires parsing to be useful.

2. **Alert flag > timestamp flag** — `~/.a2a-alert` is zero bytes and stat-only.
   No parsing needed. `test -f ~/.a2a-alert` is O(1) and never yields stale data.

3. **Home dir > workspace dir** — `~/A2A-INBOX.md` lives at the user's home so it
   survives workspace renames and is accessible by all agents on the same machine,
   not just the OpenClaw workspace.

4. **Deduplication via content hash** — Since the bridge polls every 2 min and ack
   may race with message delivery, each message is deduped by MD5 digest of its
   JSON representation. This prevents duplicate entries in the inbox.
