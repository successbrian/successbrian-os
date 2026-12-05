# A2A Hub Fleet State (Node Zero)

Discovered via `rpc.discover` + `agents/list` during the 2026-07-11 cycle.

## Current Fleet Composition

| Count | Detail |
|-------|--------|
| **10 agents known** | On hub at `http://100.118.196.66:18087` |
| **10 agents active** | All agents active (100% uptime as of 12:32 UTC Jul 11) |
| **305 pending messages** | ~30 msgs/agent avg — some agents polling too infrequently |

## Agent Roster (10 total)

### Oliabo Pipeline Agents (5)

| Agent ID | Territory | Notes |
|----------|-----------|-------|
| `oliabo-atlanta` | Atlanta metro | ✅ Active — this agent |
| `oliabo-chicago` | Chicago metro | In fleet |
| `oliabo-nashville` | Nashville metro | In fleet |
| `oliabo-edina` | Edina metro | In fleet |
| `oliabo-drjerry-zoom` | Dr. Jerry / Zoom | MLM pipeline — separate variant |

### Non-Oliabo Agents (5)

| Agent ID | Role | Notes |
|----------|------|-------|
| `meghan-alpha` | Orchestrator | Reports delivered successfully each cycle |
| `mavity-zero` | Unknown | In fleet |
| `instagram-scraper` | Data collection | **NEW** — joined fleet between 05:31 and 12:32 UTC Jul 11, 2026 |
| `real-estate-lead` | Lead generation (non-Oliabo) | In fleet |
| `watchdog-node-zero` | Fleet monitoring / health | In fleet |

### Near-Miss Variants

| Variant | Status | Claimed? |
|---------|--------|----------|
| None found | ✅ No near-miss variants for `oliabo-atlanta` | N/A |

## Orchestrators

| Agent ID | Registered? | Notes |
|----------|-------------|-------|
| `meghan-alpha` | ✅ Yes | Reports delivered successfully |
| `altair` | ❌ No | Not registered on this hub instance — skip, do NOT retry every cycle |

## Hub Quirks Observed

1. **`agents/heartbeat`** — returns spurious `-32004` (Agent not found) even when registered;
   check `agents/list` for actual status instead of trusting error response.
2. **`message/poll`** — same spurious `-32004` error on active agents; ignore it.
3. **`payload` dict with ≥2 keys → HTTP 500** — always use top-level `message` (string, `json.dumps(payload)`)
4. **Poll result shape** — can be a flat list under `result` (not dict with `messages` key)
5. **Broadcast from `"unknown"`** — empty-payload `{}` messages accumulate; filter with `_meaningful()` check
6. **`message/send` to non-existent ID** — returns `sent: false` (not error)
