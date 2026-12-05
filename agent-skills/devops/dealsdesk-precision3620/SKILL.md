---
name: dealsdesk-precision3620
description: Precision 3620 DealsDesk node — AI sourcing, deal hunting.
category: devops
tags: [dealsdesk, precision3620, ai-sourcing, deal-hunting, anythingllm]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Precision 3620 — DealsDesk Dedicated Node

**Trigger:** Use when deploying or managing the Precision 3620 as DealsDesk's dedicated workstation. This node is 100% owned by DealsDesk.

**Authority:** DealsDesk (VP Deals) — Altair manages infrastructure only.

---

## Hardware Specification (from `public.owned_hardware` id=12)

- **CPU:** Intel Xeon E3-1220 v5 (4C/4T, 3.0 GHz, 80W, LGA1151)
- **RAM:** 16GB DDR4-2133
- **GPU:** Nvidia Quadro K420 / K620 (2GB VRAM, ~30W TDP)
- **Storage:** 256GB Patriot SSD
- **Network:** 1GbE
- **Location:** rack-1
- **Status:** planned

---

## Service Inventory (DealsDesk ONLY)

| Service | Purpose | Port | Resources |
|---------|---------|------|-----------|
| DealsDesk AnythingLLM | Private workspace: deal-hunting, pricing, procurement, sourcing | 3001 | 4GB RAM, 2C, 20GB |
| DealsDesk AI Sourcing | AI sourcing, deal hunting, pricing, procurement pipelines | — | 2GB RAM, 1C |
| DealsDesk Telegram Bot | Brian notifications, deal alerts, approval requests | — | 500MB RAM |
| Deal Pipeline DB | Local PostgreSQL for deal tracking | 5433 | 2GB RAM, 1C, 10GB |
| Price Refresh | Automated price monitoring (eBay, Amazon, etc.) | — | 1GB RAM, 1C |
| Flip Pipeline | Deal → purchase → list → sell workflow | — | 1GB RAM, 1C |
| Procurement Workflow | PO creation, approval, tracking, receiving | — | 500MB RAM |
| Build Swap Manager | Hardware build tracking, component swaps | — | 500MB RAM |

---

## What Runs HERE (DealsDesk ONLY)

- All DealsDesk AI sourcing / deal hunting logic
- DealsDesk private AnythingLLM workspace
- DealsDesk Telegram bot
- Deal pipeline database
- Price monitoring / procurement workflows
- Flip pipeline / build swap management

---

## What Does NOT Run Here (Runs on Echo)

- A2A Hub (Echo only)
- Lyra / SBOS (Echo only)
- Shared AnythingLLM workspaces (Echo only)
- Qdrant Vector DB (Echo only)
- PgBouncer for people_unified (Echo only)
- step-ca / Tailscale / Vault / Pi-hole (Echo only)
- Prometheus / Grafana / Loki (Echo only)

---

## Network & Access

- **Tailscale:** Connects to Echo subnet router for fleet access
- **PostgreSQL:** Connects to DL380s for people_unified queries via PgBouncer on Echo
- **A2A:** Connects to Echo A2A Hub (WebSocket) for agent communication
- **AnythingLLM:** Local instance, no external dependencies

---

## Resource Budget (Precision 3620: 16GB RAM, 4C/4T, 256GB SSD)

| Category | RAM | CPU | Disk |
|----------|-----|-----|------|
| DealsDesk AnythingLLM | 4GB | 2C | 20GB |
| AI Sourcing / Deal Hunting | 2GB | 1C | 10GB |
| Telegram Bot | 0.5GB | 0.1C | 1GB |
| Deal Pipeline DB | 2GB | 1C | 10GB |
| Price Refresh / Flip Pipeline | 2GB | 1C | 5GB |
| Procurement / Build Swap | 1GB | 0.5C | 5GB |
| OS + Overhead | 2GB | 0.5C | 20GB |
| **Total** | **~11.5GB** | **~6C** | **~70GB** |
| **Headroom** | **~4.5GB** | **0C** (4T) | **~186GB** |

**Note:** 4C/4T physical cores; no hyperthreading.

---

## Deployment Checklist

### Phase 0 (Week 1)
- [ ] Provision Precision 3620 hardware
- [ ] Install OS (Ubuntu 22.04 / Debian 12)
- [ ] Configure Tailscale → Echo subnet router
- [ ] Deploy local PostgreSQL (Deal DB)
- [ ] Deploy DealsDesk AnythingLLM instance
- [ ] Configure A2A client → Echo Hub

### Phase 1 (Week 2)
- [ ] Deploy DealsDesk AI Sourcing pipeline
- [ ] Deploy Telegram bot
- [ ] Deploy Price Refresh / Flip Pipeline
- [ ] Deploy Procurement Workflow / Build Swap Manager
- [ ] Configure A2A registration on Echo Hub

### Phase 2 (Week 3-4)
- [ ] Migrate DealsDesk workflows from Alpha
- [ ] Validate end-to-end deal flow
- [ ] Load test AI sourcing pipelines

---

## Configuration Patterns

### Local PostgreSQL (Deal DB)
```yaml
# /etc/postgresql/16/main/postgresql.conf additions
max_connections = 100
shared_buffers = 2GB
effective_cache_size = 6GB
work_mem = 64MB
maintenance_work_mem = 512MB
```

### DealsDesk AnythingLLM
```yaml
# docker-compose.yml
services:
  anythingllm:
    image: mintplexlabs/anythingllm:latest
    ports:
      - "3001:3001"
    environment:
      - STORAGE_DIR=/app/data
      - WORKSPACE_NAME=dealsdesk
    volumes:
      - ./data:/app/data
    deploy:
      resources:
        limits:
          memory: 4G
          cpus: '2'
```

### Tailscale (to Echo)
```bash
# On Precision 3620
sudo tailscale up --advertise-routes=10.0.0.0/24
# Authorize in Echo's Tailscale admin console
```

---

## Verification Queries

```sql
-- Precision 3620 services
SELECT * FROM public.node_services WHERE node_name = 'Precision 3620' ORDER BY service_category, service_name;

-- DealsDesk-only services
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

1. Provision Precision 3620 (hardware ready, specs in owned_hardware)
2. Deploy DealsDesk services in Phase 0 order
3. Register on A2A Hub (Echo)
4. Validate end-to-end deal flow