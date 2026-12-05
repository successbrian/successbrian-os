# N8N Automations Initiative — Full Inventory & Architecture (Sep 2026)

## Initiative Created

| Field | Value |
|-------|-------|
| Initiative ID | 16 |
| Name | N8N Automations |
| Type | finite |
| Status | planning |
| Lead Agent | altair |
| Created By | altair |

## Goal Hierarchy (10 Goals under Initiative 16)

| Goal ID | Title | Priority | Source | Status |
|---------|-------|----------|--------|--------|
| 1628 | Oliabo Email Outreach Orchestration | critical | oliabo-outreach | active |
| 1623 | MSV Queue Manager - Redis Replacement | high | msv-redis-replacement | active |
| 1627 | Multi-Source Enrichment Pipeline | high | enrichment-pipeline | active |
| 1629 | Custom Search Engine Orchestration | high | search-engine | active |
| 1631 | Production Tracker Auto-Reaction Workflows | high | production-reactions | active |
| 1635 | High-Volume Work Queue Integration | high | hvwq-integration | active |
| 1630 | Vera/MSV Special-Case Enrichment Workflows | medium | special-case-enrichment | active |
| 1632 | Rural Freeze Prep Enhancements | medium | rural-freeze-prep | active |
| 1633 | Agent Comms / A2A Hub Workflows | medium | a2a-hub | active |
| 1634 | Penny/ML Monitoring Workflows | medium | penny-monitoring | active |

## Graph Topology (ecosystem_central.graph_nodes + graph_edges)

### Nodes
| ID | Name | Kind | Status |
|----|------|------|--------|
| 2 | Operations | operation | active |
| 53 | N8N Automations | operation | planning |
| 54 | MSV Queue Manager - Redis Replacement | activity | planning |
| 55 | Multi-Source Enrichment Pipeline | activity | planning |
| 56 | Oliabo Email Outreach Orchestration | activity | planning |
| 57 | Custom Search Engine Orchestration | activity | planning |
| 58 | Vera/MSV Special-Case Enrichment Workflows | activity | planning |
| 59 | Production Tracker Auto-Reaction Workflows | activity | planning |
| 60 | Rural Freeze Prep Enhancements | activity | planning |
| 61 | Agent Comms / A2A Hub Workflows | activity | planning |
| 62 | Penny/ML Monitoring Workflows | activity | planning |
| 63 | High-Volume Work Queue Integration | activity | planning |

### Edges (all `feeds`, weight=1.0, confidence=confirmed)
```
2  (Operations)  → 53 (N8N Automations)
53 → 54 (MSV Queue Manager)
53 → 55 (Multi-Source Enrichment Pipeline)
53 → 56 (Oliabo Email Outreach Orchestration)
53 → 57 (Custom Search Engine Orchestration)
53 → 58 (Vera/MSV Special-Case Enrichment)
53 → 59 (Production Tracker Auto-Reactions)
53 → 60 (Rural Freeze Prep Enhancements)
53 → 61 (Agent Comms / A2A Hub Workflows)
53 → 62 (Penny/ML Monitoring Workflows)
53 → 63 (High-Volume Work Queue Integration)
```

## Architecture Context

### Node Zero (srv1485029, Hostinger VPS, 100.118.196.66)
- **Single n8n instance**: bare-metal systemd service (`n8n.service`)
- **Database**: `/root/.n8n/database.sqlite` (SQLite)
- **Port**: 5678
- **Current workflows**: 16 total (11 active, 5 inactive)
- **No Docker, no Postgres** — verified Sep 2026

### Alpha SBOS (100.118.53.47)
- **SBOS initiative hierarchy**: `public.initiatives`, `public.goals`, `graph_nodes`, `graph_edges`
- **ecosystem_central** database
- **NOT the n8n host** — do not conflate

### Redis Role (Preserved)
- High-throughput task ingestion (scraper streams)
- A2A hub messaging
- Dead-letter queues
- Real-time counters / rate limiting
- **n8n is orchestration layer; Redis is ingestion buffer**

## Task Routing Boundary (Critical)

**Simple tasks → High-Volume Work Queue. Complex tasks → n8n.**

Per Initiative 14 scope: "Clear separation between simple recurring tasks (handled by workers) and complex workflows (handled by cron or n8n)."

| Layer | Handles | Infrastructure |
|-------|---------|----------------|
| **HWQ** (Initiative 14/Operations) | Simple atomic tasks | `successbrian_os.high_volume_work_queue`, gamma-worker |
| **n8n** (Initiative 16) | Complex multi-step workflows | Node Zero bare-metal n8n.service + SQLite |

**HWQ task types:** shell, sql, http, process, monitor
**n8n triggers:** conditional branching, retries, webhooks, visual monitoring, multi-step state

**Decision test:** Before building an n8n workflow, ask: "Could this be a single `task_type` row in `high_volume_work_queue`?" If yes → HWQ, not n8n.

See `references/task-routing-boundary.md` for the full classification table and decision flowchart.

## Goal Details

### 1. MSV Queue Manager - Redis Replacement (ID 1623, high)
Replace dead Redis bridge with n8n scheduling/retry/monitoring for MSV enrichment. Special-circumstance workflow (core MSV stays under Operations). Trigger: cron 6hr → query `people.tasks` (task_type=msv_enrich, status=pending, LIMIT 100) → HTTP Request to Python scraper → upsert results → mark tasks completed → dead-letter failures.

### 2. Multi-Source Enrichment Pipeline (ID 1627, high)
n8n orchestrates conditional, time-staggered pipeline: MSV lookup → Holehe email validation → Social mapping (Maigret) → Vera last-resort → Identity resolution → Outreach scoring. Staggered: YouTube gatekeeper 15-30min, email/social/Vera off-peak, daily scope snapshot 00:05 UTC.

### 3. Oliabo Email Outreach Orchestration (ID 1628, critical)
**Unblocks 2 CRITICAL production alerts.** Four workflows:
- WF1: Daily Send Orchestrator (06:00/08:00/10:00/12:00 per tz) — query outreach.queue, inject tracking pixel + wrap links, Gmail SMTP, 6am-2pm local window
- WF2: Engagement Aggregator (15min) — read email_recipients opens/clicks → event_stream → outreach_daily_metrics → funnel advance
- WF3: Event Registration Funnel (webhook /api/register) — Edina/Zoom RSVPs → funnel_entries
- WF4: Daily Goal Rollup (23:55) — aggregate → sbos_goals + velocity_events

### 4. Custom Search Engine Orchestration (ID 1629, high)
n8n calls stateless HTTP engine at port 9100: POST /search, /company/employees, /identity/resolve, /contacts/map, GET /health, /stats/domains. n8n handles scheduling/retries/visibility; Python service handles async I/O/token buckets.

### 5. Production Tracker Auto-Reaction Workflows (ID 1631, high)
Migrate `production_reactions.py` CLI (--fix-msv, --fix-oliabo, --fix-revenue) into visual n8n workflows. Deploy production-tracker-hourly (5 * * * *) and production-tracker-daily (0 1 * * *) as n8n cron workflows (currently NOT RUNNING as cron jobs).

### 6. High-Volume Work Queue Integration (ID 1635, high)
Define HWQ/n8n boundary, task_type taxonomy, worker routing, retry policies, monitoring.
Simple tasks (shell/sql/http/process/monitor) → `successbrian_os.high_volume_work_queue` (Init 14).
Complex workflows → n8n (Init 16).
See `references/task-routing-boundary.md` for decision flowchart.

### 7. Vera/MSV Special-Case Enrichment Workflows (ID 1630, medium)
One-off: targeted Vera runs for specific record sets, MSV re-lookup for failed batches, Holehe re-validation campaigns. Triggered via webhook or manual n8n execution.

### 8. Rural Freeze Prep Enhancements (ID 1632, medium)
Extend deployed 2-workflow system (outbound 14-node + inbound 10-node, 28/28 checks pass). Add: multi-plumber routing, dynamic wait times, homeowner ETA notifications, plumber performance dashboards, Twilio cost tracking.

### 9. Agent Comms / A2A Hub Workflows (ID 1633, medium)
Formalize existing 4 workflows (Send ×2, Poll ×2) with error handling, retry logic, message deduplication, delivery confirmation tracking. Add monitoring dashboard for A2A message flow health.

### 10. Penny/ML Monitoring Workflows (ID 1634, medium)
Consolidate: Gemini Daily Verify (4am), Penny Pre-Verify (hourly SearXNG), Penny Monitor (6hr free models). Add model health checks, quota tracking, fallback chain visualization, automatic gateway restart on degradation.

## Deployment Rules

1. **Verify Node Zero runtime before every deploy:**
   ```bash
   ssh root@100.118.196.66 'hostname; systemctl is-active n8n.service; systemctl is-enabled n8n.service; test -f /root/.n8n/database.sqlite'
   ```

2. **Import via direct SQLite insert** (REST API JWT auth broken):
   - workflow_entity + workflow_history + shared_workflow (all 3 required)
   - Restart n8n.service after insert for webhook registration

3. **SBOS initiative creation on Alpha SBOS (100.118.53.47):**
   - Use `public.initiatives`, `public.goals` (status: active/completed/cancelled/blocked — NO planning)
   - Insert graph_nodes + graph_edges after verifying live schema

4. **Never create duplicate n8n instances** — Node Zero is the single host

## References
- `references/task-routing-boundary.md` — HWQ vs n8n decision flowchart
- `references/node-zero-sbos-scope.md` — SBOS authority boundary, scope model
- `references/2026-08-04-msv-n8n-architecture.md` — Redis vs n8n architecture decision
- `references/msv-redis-replacement-audit-2026-09.md` — Archived workflow audit
- `references/enrichment-pipeline-orchestration.md` — Pipeline orchestration pattern
- `references/production-tracking-integration-aug31-2026.md` — Production tracker + n8n integration
- `references/oliabo-email-infrastructure.md` — Oliabo email stack details
- `references/rural-freeze-prep-workflow-aug2026.md` — Rural dispatch system
- `references/n8n-fresno-aug2026-state.md` — Node Zero n8n state