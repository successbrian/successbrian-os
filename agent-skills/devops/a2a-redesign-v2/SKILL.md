---
name: a2a-redesign-v2
description: Multi-node A2A v2 — mTLS, etcd, capability routing, Lyra hub
category: devops
tags: [a2a, multi-node, mtls, etcd, protocol-redesign]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# A2A Protocol v2 — Multi-Node Architecture

**Trigger:** Use when migrating agents to dedicated nodes. Replaces single-node JSON-RPC hub with distributed, authenticated, capability-aware messaging.

**Decision Authority:** Altair (VP Infrastructure) — this is the canonical spec.

---

## Architectural Decisions (Non-Negotiable)

| Decision | Choice | Rationale |
|----------|--------|-----------|
| **Hub Location** | Co-located with Lyra on Echo node | Lyra = health monitor, needs zero-latency access to all agent heartbeats; Echo hosts SBOS + support services |
| **Transport** | WebSocket (WSS) + JSON-RPC 2.0 | Full-duplex, firewall-friendly, native browser support, streaming capable |
| **Auth** | mTLS (mutual TLS) + short-lived JWT | Zero-trust network, per-agent identity, no shared secrets |
| **Service Discovery** | etcd cluster (3 nodes) | Consistent, watch-based, TTL heartbeats, multi-datacenter ready |
| **Routing** | Capability-based (not agent-ID) | "route to any agent with `enrichment` capability" > "route to oliabo-lead" |
| **Message Patterns** | Req/Resp, Pub/Sub, Streaming, Fire-forget | All patterns first-class, not bolted on |
| **Serialization** | JSON (human-readable) + optional msgpack | Debugging > binary efficiency at our scale |
| **Delivery Guarantees** | At-least-once + idempotency keys | Simpler than exactly-once, works with retries |

---

## Network Topology

```
┌─────────────────────────────────────────────────────────────────┐
│                        etcd Cluster (3)                          │
│  [Echo] [Alpha] [Bravo]  — service registry, config, locks      │
└─────────────────────────────────────────────────────────────────┘
                              │
              ┌───────────────┼───────────────┐
              ▼               ▼               ▼
        ┌─────────┐     ┌─────────┐     ┌─────────┐
        │  Echo   │     │ Alpha   │     │ Bravo   │
        │  Node   │     │ Node    │     │ Node    │
        │         │     │         │     │         │
        │ A2A Hub │     │ AI      │     │ AI      │
        │ Lyra    │     │ Inference│     │ Inference│
        │ SBOS    │     │ (96GB)  │     │ (96GB)  │
        │ Support │     │         │     │         │
        │ Postgres│     │         │     │         │
        │ (eco)   │     │         │     │         │
        │ Redis   │     │         │     │         │
        │ etcd    │     │ etcd    │     │ etcd    │
        └────┬────┘     └────┬────┘     └────┬────┘
             │               │               │
             └───────────────┼───────────────┘
                             ▼
        ┌─────────────────────────────────────────┐
        │           DL380 Cluster                  │
        │  ┌──────────────┐  ┌──────────────┐     │
        │  │ DL380 Node 1 │  │ DL380 Node 2 │     │
        │  │ people_unified│  │ people_unified│     │
        │  │ primary       │  │ replica       │     │
        │  │ scrapers/enr  │  │ scrapers/enr  │     │
        │  └──────────────┘  └──────────────┘     │
        └─────────────────────────────────────────┘
                             ▼
                    ┌─────────────────┐
                    │   Charlie1/2    │
                    │  (Aoostar MACO) │
                    │  AI Inference   │
                    └─────────────────┘
                             ▼
                    ┌─────────────────┐
                    │  Precision 3620 │
                    │  (DealsDesk)    │
                    └─────────────────┘
```

**Node Ownership & Roles:**
- **Echo Node (SHARED — all agents)** — A2A Hub, Lyra, SBOS, ecosystem support services, **PostgreSQL (ecosystem_central)**, **Redis (hub pub/sub + Brian queue)**, etcd (PRIMARY)
- **Precision 3620 (DealsDesk 100%)** — All DealsDesk code, DealsDesk AnythingLLM workspace, Deal DB, Telegram bot, scrapers
- **K11-Alpha / K11-Bravo (SHARED — AI Inference)** — GMKtec K11, Ryzen 9 7950X, 96GB DDR5, **OCuLink port** — requires OCuLink cable + eGPU adapter + GPU for inference
- **Aoostar-Charlie1 / Aoostar-Charlie2 (SHARED — AI Inference)** — Aoostar MACO, Ryzen 9 7940HS, 64GB DDR5, **OCuLink port** — requires OCuLink cable + eGPU adapter + GPU for inference
- **DL380 Node 1/2 (SHARED — people_unified DB)** — PostgreSQL primary/replica + scrapers/enrichment workers (initial) + **GPU inference (dual Intel Arc Pro B70 32GB each, throttled 150W-170W, 64GB VRAM per DL380) — PRIMARY 70B Q6 INFERENCE FLEET: Nemotron-3-Ultra 70B Q6, Llama-3.1 70B Instruct Q6, Qwen-2.5 72B Instruct Q6, DeepSeek-Coder-V2 70B Q6, Command-R 70B Q6. ALL Q6 ONLY. No Q5/Q4/Q3 needed elsewhere.**
- **Zero Node** — DECOMMISSIONED (services migrated)
- **Future Nodes** — Join etcd, register agents, connect to Hub

---

## Protocol Specification

### 1. Connection Establishment

```
Agent → Hub: WebSocket Upgrade (WSS)
  Headers:
    Authorization: Bearer <JWT>        # Short-lived (5 min), signed by hub CA
    X-Agent-ID: <agent-id>             # e.g., "oliabo-lead"
    X-Capabilities: <csv>              # e.g., "enrichment,scouting,lead-scoring"
    X-Node: <node-id>                  # e.g., "zero"
    X-Version: 2                       # Protocol version
```

**JWT Claims:**
```json
{
  "sub": "oliabo-lead",
  "cap": ["enrichment", "scouting", "lead-scoring"],
  "node": "echo",
  "iat": 1724352000,
  "exp": 1724352300,
  "iss": "a2a-hub"
}
```

**mTLS:** Both sides verify certs. Hub CA signs agent certs on registration. Certs rotate daily.

### 2. Message Framing (JSON-RPC 2.0 over WebSocket)

```json
{
  "jsonrpc": "2.0",
  "id": "req-1724352000-abc123",
  "method": "capability/invoke",
  "params": {
    "capability": "enrichment",
    "payload": { "person_id": 12345, "depth": "full" },
    "idempotency_key": "enrich-12345-2026-08-22"
  }
}
```

**Methods (v2):**

| Method | Direction | Purpose |
|--------|-----------|---------|
| `agent/register` | Agent→Hub | Register with capabilities |
| `agent/heartbeat` | Agent→Hub | Keep-alive (30s), includes health metrics |
| `agent/discover` | Agent→Hub | Find agents by capability |
| `capability/invoke` | Agent→Agent (via Hub) | Request capability execution |
| `capability/stream` | Agent→Agent | Streaming response (SSE over WS) |
| `event/publish` | Agent→Hub | Publish to topic |
| `event/subscribe` | Agent→Hub | Subscribe to topic |
| `event/unsubscribe` | Agent→Hub | Unsubscribe |
| `message/send` | Agent→Agent | Direct message (legacy compat) |
| `message/poll` | Agent→Hub | Poll inbox (legacy compat) |

### 3. Capability-Based Routing

**Agent Registration:**
```json
{
  "method": "agent/register",
  "params": {
    "agent_id": "oliabo-lead",
    "node": "zero",
    "capabilities": [
      { "name": "enrichment", "version": "2.1", "capacity": 100 },
      { "name": "lead_scoring", "version": "1.0", "capacity": 500 },
      { "name": "outreach", "version": "3.0", "capacity": 200 }
    ],
    "metadata": {
      "max_concurrent": 10,
      "preferred_payload_size_kb": 64
    }
  }
}
```

**Discovery:**
```json
{
  "method": "agent/discover",
  "params": {
    "capability": "enrichment",
    "min_version": "2.0",
    "healthy_only": true,
    "exclude_node": "zero"
  }
}
```
Returns: `{ agents: [{ agent_id, node, capability_version, load_pct, latency_ms }] }`

**Invocation (load-balanced):**
```json
{
  "method": "capability/invoke",
  "params": {
    "capability": "enrichment",
    "payload": { "person_id": 12345 },
    "routing": { "strategy": "least_loaded", "affinity": "zero" },
    "timeout_ms": 30000,
    "idempotency_key": "enrich-12345-2026-08-22"
  }
}
```

---

## Service Registry (etcd)

**Key Structure:**
```
/a2a/
  agents/
    <agent-id>/
      info          # JSON: registration payload
      heartbeat     # TTL 60s, refreshed every 30s
      metrics       # Current load, latency, error rate
  capabilities/
    <capability-name>/
      <agent-id>    # TTL 60s, value = { version, capacity, node }
  topics/
    <topic-name>/
      subscribers   # Set of agent-ids
  config/
    hub/
      jwt_secret    # Rotated daily
      ca_cert       # mTLS CA
```

**Health Checks:**
- Agent heartbeat missing > 60s → mark unhealthy, drain connections
- Hub monitors etcd for capability availability
- Alert if capability has < 2 healthy instances

---

## Authentication & Authorization

### Certificate Authority (Hub-Managed)
- Hub runs internal CA (step-ca or smallstep)
- Agents request cert on registration: `POST /ca/sign` with CSR
- Cert valid 24h, auto-renewed at 12h
- Hub validates client cert on every WebSocket upgrade

### JWT Token Flow
1. Agent connects with mTLS (proves identity)
2. Hub issues JWT (5 min) with capabilities + node
3. Agent includes JWT in `Authorization` header
4. Hub verifies JWT on each message (fast, no DB lookup)
5. Token refresh via `agent/heartbeat` response

### Authorization Model
- **Agent-to-Agent:** Any registered agent can invoke any capability
- **Topic Pub/Sub:** Any agent can publish/subscribe
- **Admin Operations:** Only `altair`, `meghan-alpha`, `lyra` can:
  - Register/unregister agents
  - Modify capability registry
  - Access `/a2a/config/*` in etcd

---

## Message Patterns

### Request/Response (capability/invoke)
```
Client → Hub → Target Agent
Target Agent → Hub → Client
```
- Timeout: per-request (default 30s)
- Idempotency key required for mutations
- Response includes `execution_time_ms`, `agent_id`

### Pub/Sub (event/publish + event/subscribe)
```
Publisher → Hub → All Subscribers
```
- Topics: `intel`, `alerts`, `tasks`, `health`, `fleet-status`, `revenue`
- At-least-once delivery, subscriber acks
- Hub persists last 1000 messages per topic (Redis backend)

### Streaming (capability/stream)
```
Client → Hub → Agent (WebSocket frames)
Agent → Hub → Client (multiple frames, final frame has `"final": true`)
```
- For long-running ops (scraping, training, bulk enrichment)
- Progress updates every 1-5s
- Client can cancel via `capability/cancel` with same idempotency key

### Fire-and-Forget (message/send)
- No response expected
- Hub persists to recipient's inbox
- Recipient polls or receives via WebSocket push

---

## Migration Strategy (Phased)

### Phase 0: Foundation (Week 1)
- [ ] Deploy etcd cluster (3 nodes: Echo, Alpha, Bravo)
- [ ] Deploy A2A Hub v2 on Echo node (WebSocket + mTLS + JWT)
- [ ] Build agent SDK (Python) with auto-reconnect, heartbeat, capability registration
- [ ] Health check endpoints: `/health`, `/ready`, `/metrics`
- [ ] Migrate PostgreSQL (ecosystem_central) + Redis from Alpha to Echo
- [ ] Deploy DL380 Node 1 + 2 with PostgreSQL (people_unified primary/replica)
- [ ] Migrate people_unified from Alpha to DL380s
- [ ] Decommission Zero node (migrate verified scrapers to Alpha/Bravo)
- [ ] Deploy Precision 3620 for DealsDesk (dedicated)
- [ ] Deploy Echo node shared services (PgBouncer, step-ca, Tailscale router, Prometheus/Grafana/Loki, Vault, Pi-hole)

### Phase 1: Dual-Run (Week 2)
- [ ] Run v2 hub alongside v1 hub
- [ ] Migrate `altair`, `lyra`, `meghan-alpha` to v2 SDK
- [ ] Bridge: v2 hub forwards v1 messages to v1 hub (and vice versa)
- [ ] Verify zero message loss for 48h

### Phase 2: Agent Migration (Week 3-4)
Priority order:
1. **Lyra** (co-located with hub on Echo) — immediate
2. **Verified MSV scrapers** → K11-Alpha/K11-Bravo (GPU inference nodes)
3. **Oliabo agents** → Echo (support services node)
4. **Enrichment workers** → Echo (support services node)
5. **DealsDesk** → Precision 3620 (dedicated DealsDesk node)
6. **Legacy cron agents** → Echo or retire
7. **GPU inference workers** → K11-Alpha/K11-Bravo + Aoostar-Charlie1/2 + DL380s
8. **Scrapers/enrichment workers** → DL380 Node 1 + 2 (initial hosting)

### Phase 3: Cutover (Week 5)
- [ ] Shutdown v1 hub
- [ ] Remove v1 SDK from all agents
- [ ] Update monitoring/dashboards
- [ ] Document new operational procedures

### Phase 4: Advanced (Week 6+)
- [ ] Capability-based autoscaling (spin up agents when load > 80%)
- [ ] Cross-datacenter etcd (if multi-region)
- [ ] Message replay/debugging UI

---

## SDK Interface (Python)

```python
# a2a_sdk/client.py
class A2AClient:
    def __init__(self, agent_id: str, capabilities: List[str], node: str):
        self.agent_id = agent_id
        self.capabilities = capabilities
        self.node = node
        self._ws = None
        self._jwt = None
        self._cert = None
    
    async def connect(self):
        # 1. Load/generate mTLS cert
        # 2. Connect WSS with cert + JWT
        # 3. Register with capabilities
        # 4. Start heartbeat task
    
    async def invoke(self, capability: str, payload: dict, 
                     timeout_ms=30000, routing: dict=None) -> dict:
        # Returns { result, agent_id, execution_time_ms }
    
    async def stream(self, capability: str, payload: dict) -> AsyncIterator[dict]:
        # Yields progress frames, final frame has "final": true
    
    async def publish(self, topic: str, payload: dict):
        # Fire-and-forget to topic
    
    async def subscribe(self, topic: str, handler: Callable):
        # Register handler for topic messages
    
    async def discover(self, capability: str, **filters) -> List[AgentInfo]:
        # Returns healthy agents with capability
    
    async def health(self) -> HealthStatus:
        # Current load, latency, error rate
```

**Auto-reconnect:** Exponential backoff (1s, 2s, 4s, 8s, max 60s) + jitter

---

## Operational Procedures

### Adding a New Agent Node
```bash
# 1. Provision node, install etcd, join cluster
etcdctl --endpoints=https://echo:2379,https://alpha:2379 member add <node-name> --peer-urls=https://<node-name>:2380

# 2. Deploy agent(s) with A2A SDK v2
# 3. Agent auto-registers on startup
# 4. Verify in etcd:
etcdctl get /a2a/agents/<new-agent-id> --prefix
```

### Rotating Hub CA (Monthly)
```bash
# 1. Generate new CA
step ca init --name="A2A Hub CA" --dns=lyra-node --address=:9000

# 2. Distribute new root cert to all nodes (etcd /a2a/config/hub/ca_cert)
# 3. Agents auto-renew certs on next heartbeat (24h validity)
# 4. Revoke old CA after 48h grace period
```

### Debugging Commands
```bash
# List all agents with capabilities
etcdctl get /a2a/agents --prefix -w json | jq '.[] | {id: .key, ...}'

# Check capability availability
etcdctl get /a2a/capabilities/enrichment --prefix

# Hub metrics
curl -s https://lyra-node:18088/metrics | grep a2a_

# Trace message flow (hub logs)
journalctl -u a2a-hub -f | grep <idempotency_key>
```

---

## Compatibility Layer (v1 → v2)

**Bridge Service:** `a2a-v1-bridge.service` on Lyra node
- Registers as `legacy-bridge` on v2 hub
- Connects to v1 hub (127.0.0.1:18087)
- Translates v1 JSON-RPC ↔ v2 capability/event messages
- Maps v1 agent IDs → v2 capabilities

**v1 Methods Mapped:**
| v1 Method | v2 Equivalent |
|-----------|---------------|
| `agents/register` | `agent/register` (capabilities inferred) |
| `message/send` | `capability/invoke` or `message/send` |
| `message/poll` | `event/subscribe` + inbox |
| `agents/heartbeat` | `agent/heartbeat` |

---

## Monitoring & Alerting

**Key Metrics (Prometheus):**
- `a2a_hub_connected_agents` (gauge)
- `a2a_hub_messages_total` (counter, by method, status)
- `a2a_hub_latency_seconds` (histogram)
- `a2a_agent_heartbeat_age_seconds` (gauge)
- `a2a_capability_invocations_total` (counter, by capability, agent)
- `a2a_capability_errors_total` (counter, by capability, error_type)
- `a2a_topic_subscribers` (gauge, by topic)

**Alerts:**
- `a2a_hub_connected_agents < 2` for 5m → critical
- Any capability with 0 healthy agents → critical
- Agent heartbeat age > 120s → warning
- P99 latency > 10s → warning
- Certificate expiry < 24h → warning

---

## Rollback Plan

If v2 causes production issues:
1. Stop deploying new agents on v2
2. Migrate migrated agents back to v1 SDK
3. Shutdown v2 hub
4. v1 hub continues operating unchanged
5. etcd cluster can remain (used by other systems) or decommission

**Rollback trigger:** Any v2-related message loss, >5% error rate, or hub instability > 15min.

---

## Files to Create

```
/home/successbrian/scripts/a2a-hub-v2/          # Hub server (Go/Rust preferred)
/home/successbrian/scripts/a2a-sdk-python/      # Python SDK
/home/successbrian/scripts/a2a-v1-bridge/       # Compatibility bridge
/etc/systemd/system/a2a-hub-v2.service
/etc/systemd/system/a2a-v1-bridge.service
/home/successbrian/config/a2a-v2/               # Certs, JWT keys, config
```

---

## Decision Log

| Date | Decision | Made By |
|------|----------|---------|
| 2026-08-22 | Hub co-located with Echo node (Lyra + SBOS) | Altair |
| 2026-08-22 | WebSocket + JSON-RPC 2.0 | Altair |
| 2026-08-22 | mTLS + JWT (5min) auth | Altair |
| 2026-08-22 | etcd for service registry | Altair |
| 2026-08-22 | Capability-based routing | Altair |
| 2026-08-22 | At-least-once + idempotency keys | Altair |
| 2026-08-22 | Migration: dual-run → phased → cutover | Altair |

---

## Next Actions

1. **Altair:** Provision Lyra node for hub + etcd
2. **Altair:** Build hub v2 (Go recommended for WebSocket perf)
3. **Altair:** Build Python SDK with auto-reconnect
4. **Lyra:** Validate hub health endpoints
5. **Altair:** Deploy etcd cluster
6. **Altair:** Start dual-run with bridge