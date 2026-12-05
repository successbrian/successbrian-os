# Cross-Machine Communication Patterns (Alpha ↔ Node Zero)

The ecosystem spans two physically separate machines that need to communicate. Every channel has failure modes. No single channel should be the only path.

## Available Channels

| Channel | Alpha→Zero | Zero→Alpha | Notes |
|---------|-----------|-----------|-------|
| **A2A Hub** (port 18087) | ✅ message/send | ✅ message/send | Both can send. But `message/poll` required on both sides — **messages are queued**, not pushed. Empty payloads observed when sender's message format doesn't match hub expectations (v3.0.0). |
| **SSH** (port 22) | ❌ as of Jul 13 | ❌ as of Jul 13 | Host key changed on Zero. Keys not exchanged. **Chicken-and-egg problem** — need comms to set up comms. |
| **PostgreSQL knowledge_bridge** | ✅ (writes to llm_trainer.altair.knowledge_bridge) | ❓ | Zero agents (mavity-zero) don't consistently reach the same `altair.knowledge_bridge` table. Watchdog-node-zero writes to it, but Mavity's access is unclear. |
| **intel_hub_prod** database | Indirect | ✅ (Mavity's pipeline writes here) | Zero's Mavity pipeline writes to `priority_comms`, `extracted_contacts`, etc. Alpha can query but doesn't automatically poll. |
| **Telegram** (via Brian) | ✅ | ✅ | Brian is the human bridge. Reliable but requires his attention. Falls back to this when machine-to-machine fails. |
| **Tailscale SSH** | ❌ | ❌ | Tailscale SSH auth rules block standard key-based access. Port 22 open but connection closed immediately. |
| **Web API** (port 8080) | ✅ | ✅ | Open on both machines but no agent-level protocol defined for command execution. Future candidate. |

## Observed Failure Modes (Jul 13, 2026)

### Empty A2A Payload
Mavity-zero responded to Altair's A2A messages but the `payload` field was an empty object `{}`. The message was delivered and the `from_agent` was correct, but the actual content (SSH public key) was lost.

**Suspected cause:** The `message/send` method on the agent's side constructed the payload differently than the hub (v3.0.0) expected. The hub accepts a `message` field in the params that gets placed in the payload, but if the sender uses a different format (e.g. puts text in `text_content` or a nested object), the hub stores it but doesn't expose it.

**Workaround:** Telegram as fallback channel. Brian relayed the key verbally between machines.

### Knowledge Bridge Reachability
Mavity writes to `intel_hub_prod` database (her own pipeline tables) but doesn't consistently write to `altair.knowledge_bridge` in `llm_trainer`. Watchdog-node-zero DOES write to knowledge_bridge (seen with DeepSeek health alerts), but Mavity herself may not have credentials or access to the `altair` schema.

### SSH Setup Deadlock
To set up SSH keys between machines, you need a working communication channel. But every machine-to-machine channel either depends on SSH or has format issues:
- A2A: empty payloads
- Knowledge bridge: one-way or unreachable
- Web API: no protocol defined
- **Only working path:** Human-mediated (Brian on Telegram)

**Fix needed:** Enable at least two reliable machine-to-machine channels. The SSH key exchange is the first blocker — once SSH works, everything else can be configured remotely.

## SSH Jump Cable Setup Pattern

When SSH works (target state):

```
Node Zero (Mavity) → A2A hub → sees Lyra/Altair stale heartbeat
  → SSH to Alpha: hermes --profile lyra gateway run --replace
  → If Alpha unreachable: A2A broadcast alert

Alpha (Lyra) → A2A hub → sees Mavity-zero stale heartbeat  
  → SSH to Zero: systemctl restart mavity-scout.service
  → If Zero unreachable: knowledge_bridge alert to Altair
```

**Prerequisites:**
1. Mutual SSH keys in `~/.ssh/authorized_keys` on both machines
2. Host keys accepted (direct IP and Tailscale IP)
3. `hermes` binary accessible from SSH sessions (use absolute path: `~/.hermes/hermes-agent/venv/bin/hermes`)
4. A systemd service or systemd timer that runs the heartbeat check on each machine

## Auto-Registration Pattern

When Altair registers on the A2A hub, the hub returns `{"registered": "altair", "heartbeat_ttl": 120}`. Registration is ephemeral — the agent must heartbeat periodically to stay registered:

```bash
curl -s -X POST http://100.118.196.66:18087 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"agents/heartbeat","params":{"agent_id":"altair"}}'
```

An agent that heartbeats but was never registered will be auto-registered with default TTL. Use `agents/register` explicitly to set role and host metadata.

## Key Discovery Points

Before saying an agent or system "doesn't exist," check in this order:
1. **A2A hub `agents/list`** — shows agents across ALL machines, not just local Hermes profiles
2. **AnythingLLM workspace search** — Mavity had full ops manual and launch manual stored
3. **Session history** — Brian talks about agents regularly in past sessions
4. **Other machines** — `ls ~/.hermes/profiles/` only shows the local machine's profiles
5. **Ask Brian one question** before spending resources building
