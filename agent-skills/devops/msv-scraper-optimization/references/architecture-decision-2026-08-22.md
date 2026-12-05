---
date: 2026-08-22
author: Altair
topic: A2A v2 Architecture Decision — Echo Hub, Multi-Node Migration
---

# A2A v2 Architecture Decision — August 22, 2026

## Context

Brian directed that the ecosystem is moving to a multi-node architecture where:
- Agents get their own dedicated nodes
- Only Lyra shares a box with A2A hub
- Node Alpha becomes AI inference only (no ecosystem services)
- Zero node is decommissioned
- Alpha & Bravo (GMKtec K11, 96GB) + Aoostar24-680M-A/B (Aoostar MACO) = AI inference fleet

## Decisions Made

### Hub Location: Echo Node
- Co-located with Lyra + SBOS + support services + PostgreSQL + Redis + etcd
- Rationale: Lyra needs zero-latency access to all agent heartbeats; Echo is the "control plane" node

### Node Roles (Final)
| Node | Role | Specs |
|------|------|-------|
| **Echo** | PRIMARY — A2A Hub, Lyra, SBOS, Support, PostgreSQL, Redis, etcd | Dedicated hub node |
| **Alpha** | AI Inference only (96GB) + etcd | GMKtec K11 |
| **Bravo** | AI Inference only (96GB) + etcd | GMKtec K11 |
| **Aoostar24-680M-A/B** | AI Inference only | Aoostar MACO |
| **Zero** | DECOMMISSIONED | Services migrated to Alpha/Bravo |

### etcd Cluster (3)
- Echo, Alpha, Bravo

### Transport & Auth
- WebSocket (WSS) + JSON-RPC 2.0
- mTLS + short-lived JWT (5 min)
- Capability-based routing (not agent-ID)

### Migration Plan (6 Weeks)
| Phase | Week | Actions |
|-------|------|---------|
| 0: Foundation | 1 | etcd (Echo, Alpha, Bravo), Hub v2 on Echo, migrate PG/Redis to Echo, decommission Zero |
| 1: Dual-Run | 2 | v2 + v1 hubs, bridge, 48h zero-loss test |
| 2: Agent Migration | 3-4 | Lyra→Echo, MSV→Alpha/Bravo, Oliabo/Enrichment/DealsDesk→Echo, GPU workers→Alpha/Bravo/Aoostar24-680M-A/B |
| 3: Cutover | 5 | Shutdown v1, remove v1 SDK |
| 4: Advanced | 6+ | Autoscaling, cross-DC, replay UI |

## Session Artifacts Created

- `a2a-redesign-v2` skill (complete protocol spec, SDK, migration plan)
- Updated `msv-scraper-optimization` skill (Zero decommissioned status)
- Zero SOCKS5 tunnel deployed but Zero being phased out
- Verified MSV scrapers: 8 instances concurrent (3/browser) on Alpha/Bravo
- Chromium scrapers: 12 instances on Alpha/Bravo
- MSV Production: 10,678/day (78% above 6,000 goal)

## Files Modified This Session

- `/home/successbrian/.hermes/profiles/altair/skills/devops/a2a-redesign-v2/SKILL.md` (created + 6 patches)
- `/home/successbrian/.hermes/profiles/altair/skills/devops/msv-scraper-optimization/SKILL.md` (1 patch - Zero decommissioned status)

## Key Files in Ecosystem

- Proxy router: `/home/unified_people_pipeline/pipeline/proxy_router.py` (now routes to Alpha/Bravo)
- Firefox scraper: `/home/people_enricher/scrapers/msv/msv_scraper_firefox.py` (explicit SOCKS5 config)
- Verified MSV scraper: `/home/people_enricher/scrapers/msv/verified_msv_scraper.py` (concurrent, 3/browser)
- Dashboard API: `/home/successbrian/dashboard-api/queries.py` (includes verified_msv_enrich)
- Zero SOCKS5 service: `/etc/systemd/system/zero-socks5.service` (running but Zero being decommissioned)