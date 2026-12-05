---
name: echo-node-services
description: Echo shared services hub — AnythingLLM, Qdrant, PgBouncer.
category: devops
tags: [echo, shared-services, anythingllm, vector-db, pgbouncer, monitoring]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Echo Node Shared Services

**Trigger:** Use when deploying or managing Node Echo shared services hub. Echo is the fleet's centralized services node — all multi-agent services live here.

**Authority:** Altair (VP Infrastructure) — Echo is the fleet's shared infrastructure node.

---

## Node Echo Specification

**Hardware (from `public.owned_hardware` id=11):**
- CPU: Intel Xeon E3-1230 v6 (4C/8T, 3.5/3.9 GHz, 72W, LGA1151)
- Motherboard: Supermicro X11SSL-F (C232, DDR4, Micro-ATX)
- RAM: 4× 16GB DDR4-2666 ECC UDIMM = 64GB
- Storage: 1× 4TB M.2 NVMe (PCIe 3.0 x4) boot/data; 4× SATA3 empty
- Network: 2× 1GbE (Intel I210AT + I219LM) + 1× IPMI
- Location: rack-1

---

## Service Inventory

### Core Infrastructure (Always On)

| Service | Purpose | Port | Resources |
|---------|---------|------|-----------|
| A2A Hub v2 | WebSocket message hub (mTLS + JWT) | 18087 (WSS) | 1GB RAM, 1C |
| Lyra Agent | Fleet health monitor | — | 1GB RAM, 1C |
| SBOS | Ecosystem orchestration | — | 1GB RAM, 1C |
| PostgreSQL | ecosystem_central (A2A, huddles, knowledge_bridge, assets) | 5432 | 8GB RAM, 2C, 50GB |
| Redis | A2A pub/sub, Brian Telegram queue, caching | 6379 | 2GB RAM, 1C |
| etcd | Service registry, config, locks (3-node cluster) | 2379/2380 | 1GB RAM, 1C |
| PgBouncer | Connection pooler for people_unified (205M rows) | 6432 | 100MB RAM, 0.1C |

### Security & Network

| Service | Purpose | Port | Resources |
|---------|---------|------|-----------|
| step-ca | mTLS CA for A2A v2 (auto-rotate certs daily) | 9000 | 100MB RAM, 0.1C |
| Tailscale Subnet Router | Fleet mesh gateway (100.x.x.x) | — | 50MB RAM |
| Pi-hole | DNS filtering for all nodes | 53 (DNS) | 100MB RAM |
| HashiCorp Vault | Secrets management (API keys, DB passwords, certs) | 8200 | 500MB RAM, 0.5C |

### Observability

| Service | Purpose | Port | Resources |
|---------|---------|------|-----------|
| Prometheus | Metrics collection (all nodes) | 9090 | 1GB RAM, 1C, 10GB |
| Grafana | Dashboards | 3000 | 200MB RAM |
| Loki + Promtail | Centralized logging | 3100 | 2GB RAM, 1C, 20GB |

### Shared Intelligence (Multi-Agent)

| Service | Purpose | Port | Resources |
|---------|---------|------|-----------|
| AnythingLLM | Shared workspaces: agent-ecosystem, content-seo, hardware-fleet, training-data, model-registry, intel-reports, lead-strategies | 3001 | 8GB RAM, 2C, 50GB |
| Qdrant Vector DB | Shared embeddings/RAG for all agents | 6333 | 4GB RAM, 1C, 20GB |

### Future / Optional

| Service | Purpose | When |
|---------|---------|------|
| Borg/Restic backup target | Centralized backup destination | Phase 2 |
| NFS/Samba | Shared configs, model weights, scraped data | Phase 2 |
| CI/CD runners | GitHub Actions self-hosted | Phase 2 |
| DHCP/TFTP/PXE | Automated node provisioning | Phase 3 |

---

## Service Ownership Matrix

| Service | Owner | Access |
|---------|-------|--------|
| A2A Hub, Lyra, SBOS, PG, Redis, etcd | All agents (SHARED) | Fleet-wide |
| PgBouncer, step-ca, Tailscale, Vault | All agents (SHARED) | Fleet-wide |
| Prometheus, Grafana, Loki, Vault, Pi-hole | All agents (SHARED) | Fleet-wide |
| AnythingLLM shared workspaces | All agents (SHARED) | Fleet-wide |
| Qdrant Vector DB | All agents (SHARED) | Fleet-wide |
| DealsDesk AnythingLLM | DealsDesk ONLY (Precision 3620) | DealsDesk only |
| DealsDesk code, Deal DB, Telegram bot | DealsDesk ONLY (Precision 3620) | DealsDesk only |

---

## Resource Budget (Echo Node: 64GB RAM, 4C/8T, 4TB NVMe)

| Category | RAM | CPU | Disk |
|----------|-----|-----|------|
| Core Infra (A2A, Lyra, SBOS, PG, Redis, etcd) | 14GB | 4C | 110GB |
| PgBouncer | 0.1GB | 0.1C | 0.1GB |
| Security (step-ca, Tailscale, Vault, Pi-hole) | 1GB | 1C | 5GB |
| Observability (Prom, Grafana, Loki) | 3.5GB | 2.5C | 30GB |
| Shared Intelligence (AnythingLLM + Qdrant) | 12GB | 3C | 70GB |
| Total | ~28GB | ~8C | ~180GB |
| Headroom | 36GB | 0C (8T) | 3.8TB |

Note: 4C/8T physical cores; CPU above = thread allocation. 8T available.

---

## Deployment Phases

### Phase 0 (Week 1 - Foundation)
- [ ] Deploy etcd cluster (Echo, K11-Alpha, K11-Bravo)
- [ ] Deploy A2A Hub v2 on Echo (WebSocket + mTLS + JWT)
- [ ] Build agent SDK (Python) with auto-reconnect, heartbeat, capability registration
- [ ] Migrate PostgreSQL (ecosystem_central) + Redis from Alpha to Echo
- [ ] Deploy DL380s with people_unified (primary/replica) + dual Intel Arc Pro B70 32GB GPUs (throttled 150W-170W each, 64GB VRAM per DL380) — **PRIMARY 70B Q6 INFERENCE FLEET: Nemotron-3-Ultra 70B Q6, Llama-3.1 70B Instruct Q6, Qwen-2.5 72B Instruct Q6, DeepSeek-Coder-V2 70B Q6, Command-R 70B Q6. ALL Q6 ONLY. No Q5/Q4/Q3 needed elsewhere.**
- [ ] Deploy Precision 3620 for DealsDesk
- [ ] Deploy Echo core: PG, Redis, etcd, PgBouncer
- [ ] Deploy Echo security: step-ca, Tailscale router, Pi-hole

### Phase 1 (Week 2 - Dual-Run)
- [ ] Run v2 hub alongside v1 hub, bridge, 48h zero-loss test
- [ ] Deploy observability: Prometheus, Grafana, Loki
- [ ] Deploy Vault, step-ca, Tailscale router, Pi-hole

### Phase 2 (Week 3-4 - Intelligence)
- [ ] Deploy AnythingLLM + Qdrant on Echo
- [ ] Configure shared workspaces
- [ ] Migrate agents to shared workspaces

### Phase 3 (Week 5 - Cutover)
- [ ] Shutdown v1 hub
- [ ] Decommission Zero
- [ ] Remove v1 SDK

---

## Service Configuration Patterns

### PostgreSQL (ecosystem_central)
```yaml
# /etc/postgresql/16/main/postgresql.conf additions
max_connections = 500
shared_buffers = 8GB
effective_cache_size = 24GB
work_mem = 256MB
maintenance_work_mem = 2GB
```

### PgBouncer (people_unified pooler)
```ini
# /etc/pgbouncer/pgbouncer.ini
[databases]
people_unified = host=dl380-node-1 port=5432 dbname=people_unified

[pgbouncer]
pool_mode = transaction
max_client_conn = 1000
default_pool_size = 100
min_pool_size = 20
reserve_pool_size = 10
reserve_pool_timeout = 5
```

### Redis
```conf
# /etc/redis/redis.conf
maxmemory 2gb
maxmemory-policy allkeys-lru
save 900 1
save 300 10
save 60 10000
```

### Qdrant
```yaml
# /etc/qdrant/config.yaml
service:
  http_port: 6333
  grpc_port: 6334
storage:
  storage_path: /var/lib/qdrant
  snapshots_path: /var/lib/qdrant/snapshots
cluster:
  enabled: false
```

---

## Database Schema Updates

### New Table: public.node_services
```sql
CREATE TABLE public.node_services (
    id SERIAL PRIMARY KEY,
    node_name TEXT NOT NULL REFERENCES public.owned_hardware(name),
    service_name TEXT NOT NULL,
    service_category TEXT NOT NULL,
    port INTEGER,
    status TEXT DEFAULT 'planned',
    config JSONB DEFAULT '{}',
    resources JSONB DEFAULT '{}',
    depends_on TEXT[],
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (node_name, service_name)
);

CREATE INDEX idx_node_services_node ON public.node_services(node_name);
CREATE INDEX idx_node_services_category ON public.node_services(service_category);
```

### Update public.owned_hardware for Echo
```sql
-- Already done: id=11, Node Echo with full specs
-- Add services via node_services table
```

---

## AnythingLLM Workspace Mapping (Echo Node)

| Workspace | Purpose | Agents with Access |
|-----------|---------|-------------------|
| agent-ecosystem | Architecture, decisions, visions | All agents |
| content-seo | Keywords, strategy, rankings | Content agents |
| hardware-fleet | Deployed hardware, specs, capacity | Infra agents |
| training-data | Datasets, prompts, eval results | Training agents |
| model-registry | Model configs, prompts, eval results | ML agents |
| intel-reports | Market intel, pricing, competitor data | Intel agents |
| lead-strategies | Outreach templates, sequences | Oliabo agents |
| DealsDesk workspace | ON PRECISION 3620 ONLY | DealsDesk only |

---

## Verification Queries

```sql
-- All Echo services
SELECT * FROM public.node_services WHERE node_name = 'Node Echo' ORDER BY service_category, service_name;

-- Shared services (all agents)
SELECT * FROM public.node_services WHERE service_category IN ('core', 'security', 'observability', 'intelligence');

-- DealsDesk-only services (should be on Precision 3620)
SELECT * FROM public.node_services WHERE service_category = 'dealsdesk';

-- Resource utilization
SELECT node_name, service_category, 
       SUM((resources->>'ram_gb')::float) as total_ram_gb,
       SUM((resources->>'cpu_threads')::float) as total_cpu_threads
FROM public.node_services
GROUP BY node_name, service_category;
```

---

## Next Actions

1. Deploy Echo node (hardware ready, specs in owned_hardware)
2. Deploy core services in Phase 0 order
3. Create node_services table and populate
3. Deploy AnythingLLM + Qdrant for shared intelligence
4. Document AnythingLLM workspace access in this skill