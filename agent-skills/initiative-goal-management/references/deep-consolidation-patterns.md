# Deep Consolidation Patterns (Phase 4 — Sep 14 2026)

## Overview
This session identified 6 deep infrastructure consolidation goals (Initiative 27) plus 3 cross-cutting consolidation goals (Initiatives 23, 24, 27) — total 9 consolidation goals, 29 tasks — targeting shared functions across all 6 Phase 4 initiatives.

---

## Consolidation Layer 1: Cross-Cutting (Already in Phase 4)

| Goal | Initiative | Description |
|------|------------|-------------|
| 1679 | 24 (Content) | Unified Intel → Content Pipeline: `intel_hub_prod` → `blog_manager.ideas` + `content_queue` |
| 1680 | 23 (Revenue) | Unified Lead Pool: `lead_scraper.oliabo_leads` + Got Backup + Neumi + Le-Vel → `people_unified.campaign_targets` |
| 1681 | 27 (Hygiene) | Enrichment Health Dashboard: `enrichment.enrichment_sessions` + `holehe_progress` → auto-alert + auto-restart |

---

## Consolidation Layer 2: Deep Infrastructure (New This Session)

### Goal 1682: DB Connection Pool Layer (`db_pool.py`)
**Problem:** 824 scripts with hardcoded `PGPASSWORD` and custom `get_conn()`/`get_connection()`
**Solution:** Single module with:
- Connection pooling (pgBouncer aware)
- Per-database config (ecosystem_central, people_unified, leads_db, etc.)
- Retry logic, timeout handling, transaction context manager
- Usage: `from db_pool import get_pool, execute, fetch_one, fetch_all, transaction`

**Tasks (3):**
1. Create `db_pool.py` module
2. Migrate 10 pilot scripts to `db_pool`
3. Verify pool handles 100+ concurrent connections

### Goal 1683: Configuration Management (`config.py`)
**Problem:** 22+ scripts with hardcoded credentials
**Solution:** Single `config.py` with:
- Environment-based config (dev/staging/prod)
- Secrets from environment variables / vault
- Per-database DSNs, Redis URLs, API keys
- Usage: `from config import pg_dsn, redis_url, anythingllm_key, n8n_url`

**Tasks (3):**
1. Create `config.py` module
2. Migrate 22 scripts with hardcoded `PGPASSWORD`
3. Verify zero hardcoded credentials (`grep -r "Succe55Brian" scripts/ == 0`)

### Goal 1684: A2A Bridge Unification (`bridge.py`)
**Problem:** 12 bridge scripts doing similar things:
- `a2a-agent-bridge.py`, `altair_a2a_bridge.py`, `altair_multi_channel_bridge.py`
- `meghan_intel_bridge.py`, `n8n_bridge.py`, `redis_bridge.py`
- `redis-inbox-a2a-bridge.py`, `telegram_bridge.py`

**Solution:** Single `bridge.py` with pluggable transports:
```python
from bridge import Bridge, A2ATransport, N8NTransport, RedisTransport, TelegramTransport
bridge = Bridge(transports=[
    A2ATransport(hub_url="..."),
    N8NTransport(webhook_url="..."),
    TelegramTransport(bot_token="..."),
])
bridge.send(recipient="dealsdesk", message="...")
```

**Tasks (3):**
1. Create `bridge.py` with pluggable transports
2. Migrate 12 bridge scripts to unified bridge
3. Verify all agents communicate via unified bridge

### Goal 1685: Outbox Service Consolidation (`OutboxService`)
**Problem:** 3 separate outbox systems:
1. `pg_outbox_bridge.py` → PG outbox + Redis inbox
2. `pg_to_redis_outbox_bridge.py` → PG successbrian_outbox → Redis → Telegram
3. `outbox_freshness_check.py` → Health check

**Solution:** Single `OutboxService` class with:
- Multi-channel delivery (Telegram, n8n, email, webhook)
- Persistent dedup (content-hash, 7-day TTL)
- Per-channel priority routing
- Health monitoring built-in

**Tasks (3):**
1. Create `OutboxService` class
2. Migrate `pg_outbox_bridge` + `pg_to_redis_bridge`
3. Verify dedup + multi-channel delivery

### Goal 1686: Shared Pydantic Models (`models/`)
**Problem:** No shared models — each script uses raw tuples/dicts
**Solution:** Shared models in `/home/successbrian/scripts/models/`:
```python
# models/lead.py
class Lead(BaseModel):
    id: int
    name: str
    email: Optional[str]
    phone: Optional[str]
    campaign: str
    source: str
    pipelines: Dict = {}
    enriched: bool = False

# models/task.py  
class Task(BaseModel):
    id: int
    goal_id: int
    worker_type: str
    status: Literal['pending','active','done','failed']
    ...

# models/campaign.py
class Campaign(BaseModel):
    id: int
    name: str
    type: str
    target_audience: str
    budget: float
    status: str
```

**Tasks (4):**
1. Create `models/lead.py`
2. Create `models/task.py`
3. Create `models/campaign.py`
4. Verify models used in 10 scripts (replace raw dicts)

### Goal 1687: Job Runner Framework (`job_runner.py`)
**Problem:** 5 LLM-driven cron jobs + many standalone cron scripts
**Solution:** Single `job_runner.py` framework:
```python
class Job:
    def __init__(self, name, schedule, handler, skills=[]):
        self.name = name
        self.schedule = schedule
        self.handler = handler
        self.skills = skills

@cron("0 8 * * *")
def phase3_builder(self): ...
```

**Tasks (3):**
1. Create `job_runner.py` framework (auto-discovers jobs from `/scripts/jobs/`)
2. Migrate 5 LLM cron jobs (phase3-builder, oliabo-backend-builder, deepseek-watcher, rollup-guardian, oliabo-wf1-health-check)
3. Verify cron jobs run via job_runner, skills loaded correctly

---

## Existing Shared Infrastructure (Already Built — Cataloged This Session)

| Component | File | Purpose | Used By |
|-----------|------|---------|---------|
| Shared Spec Exchange | `shared_spec_exchange.py` | File-based spec sharing (builds, LLM models, cross-node) | Altair + DealsDesk |
| PG Outbox Bridge | `pg_outbox_bridge.py` | Durable cross-node message queue (PG + Redis) | All agents |
| PG→Redis Outbox Bridge | `pg_to_redis_outbox_bridge.py` | Outbox → Redis → Telegram with dedup | Telegram delivery |
| Cross-System Broadcaster | `cross-system-broadcaster.py` | Routes to SBOS + AnythingLLM + n8n + activity_log | All intel |
| Research Broadcaster | `research-broadcaster.py` | Deep research → knowledge_bridge + intel_entities | Entity extraction |

---

## Cross-Database Integration Map (Discovered This Session)

```
intel_hub_prod (marketplace_listings, hardware_vision, social_discoveries, promotion_intel, entity_intel)
    → blog_manager.ideas + altair.content_queue (Goal 1679)

lead_scraper (oliabo_leads, enriched_leads, search_queue)
    + Got Backup + Neumi + Le-Vel leads
    → people_unified.campaign_targets (Goal 1680)

enrichment (enrichment_sessions, holehe_progress, maigret_progress, work_log)
    → auto-alert + auto-restart via sbos-autonomous-executor (Goal 1681)

waterheater_db (leads, outreach_campaigns, market_signals, opportunity_zones)
    → Rural Freeze Prep activation (future)

cryptostreemz / business_intelligence / goal_system / contact_management
    → Empty (staging for skin launches)
```

---

## Consolidation Layer Map (Complete)

### Layer 1: Existing Shared Infrastructure (Already Built)
| Component | File | Used By |
|-----------|------|---------|
| Shared Spec Exchange | `shared_spec_exchange.py` | Altair + DealsDesk |
| PG Outbox Bridge | `pg_outbox_bridge.py` | All agents (cross-node) |
| PG→Redis Outbox Bridge | `pg_to_redis_outbox_bridge.py` | Telegram delivery |
| Cross-System Broadcaster | `cross-system-broadcaster.py` | SBOS + AnythingLLM + n8n |
| Research Broadcaster | `research-broadcaster.py` | Entity extraction pipeline |

### Layer 2: Phase 4 Consolidation Goals (Documented in SBOS)
| Goal | Initiative | Status |
|------|------------|--------|
| 1679 | 24 (Content) | Unified Intel → Content Pipeline |
| 1680 | 23 (Revenue) | Unified Lead Pool |
| 1681 | 27 (Hygiene) | Enrichment Health Dashboard |
| 1682 | 27 (Hygiene) | DB Connection Pool Layer |
| 1683 | 27 (Hygiene) | Configuration Management |
| 1684 | 27 (Hygiene) | A2A Bridge Unification |
| 1685 | 27 (Hygiene) | Outbox Service Consolidation |
| 1686 | 27 (Hygiene) | Shared Pydantic Models |
| 1687 | 27 (Hygiene) | Job Runner Framework |

### Layer 3: Cross-Database Integration
```
intel_hub_prod → blog_manager.ideas + altair.content_queue (Goal 1679)
lead_scraper → people_unified.campaign_targets (Goal 1680)
enrichment → auto-alert + auto-restart (Goal 1681)
```

### Layer 4: Shared Systems in Use (Across All 6 Initiatives)
| System | Initiatives | Consolidation |
|--------|-------------|---------------|
| n8n Workflow Layer | Revenue, Content, Affiliate, Vibe | Spec generator shared |
| Systeme.io + ClientForce | Revenue, Content, Affiliate, Vibe | Single webhook router |
| Tracking/Attribution (port 8090) | Revenue, Content, Affiliate, Vibe | Single analytics ingestion |
| Affiliate Program Registry | Revenue, Content, Affiliate, Vibe | blog_manager.affiliate_programs |
| Content Generation Pipeline | Revenue, Content, Affiliate, Social | Parameterized Shakespeare Voice |
| Worker Type Pool | All 6 | delegation_worker_types (16 types) |
| Database Schemas | All 6 | blog_manager, money_flow, lead_tracking, people_unified, ecosystem_central |

---

## Quick Wins Already Implemented (From Previous Session)

1. **Spec Generator n8n Workflow** — Content (Goal 1674) + Vibe (Goal 1674) share one
2. **CRM Webhook Router** — Single handler with source tag routing (Revenue + Content + Affiliate + Vibe)
3. **Analytics Ingestion** — Port 8090 → CTE to all 3 tracking tables
4. **Content Factory Parameterization** — One writer worker, multiple outputs

---

## Verification Results (This Session)

**Fresh ad-hoc verification: 28/28 PASSED**
- 6 initiatives (23-28)
- 50 goals (1638-1687)
- 109 tasks (1638-1687)
- 6 graph nodes, 8 edges
- 6 deep consolidation goals (1682-1687), 19 tasks
- All initiative progress_pct = 0 (new)

---

## Related Files
- `references/phase4-consolidation-patterns.md` — Cross-initiative consolidation map
- `references/phase4-deployment-patterns.md` — Phase 4 deployment SQL patterns
- `scripts/verify-phase4-deployment.py` — Ad-hoc verification script
- `scripts/verify-sbos-schema.sh` — Pre-flight verification