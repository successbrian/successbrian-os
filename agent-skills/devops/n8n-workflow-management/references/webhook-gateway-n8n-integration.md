# SBOS Universal Webhook Gateway — n8n Integration Architecture

## Overview

A **single universal FastAPI ingress** on Node Echo that receives ALL ecosystem webhooks, verifies HMAC per source, persists to `webhook_events`, matches declarative routes from `webhook_routes`, and dispatches to targets (n8n, internal handlers, A2A, knowledge_bridge, HWQ). This is the central nervous system for event-driven automation.

## Architecture

```
External Sources (DealsDesk, GitHub, Stripe, Email, Telegram, etc.)
    ↓ HTTP POST /webhook/{source}
┌─────────────────────────────────────────────────────────────────┐
│  FastAPI Gateway (Node Echo, port 8080)                         │
│  - HMAC verification per source (webhook_sources table)         │
│  - Persist raw event to webhook_events (immutable log)          │
│  - Match routes from webhook_routes (priority order)            │
│  - Dispatch to targets: n8n webhook, internal handler, A2A,     │
│    knowledge_bridge, HWQ, alert                                   │
│  - Return 202 Accepted immediately                              │
└─────────────────────────────────────────────────────────────────┘
    ↓ Routes fan out
n8n (Node Zero) ← Internal Handlers ← A2A Hub ← Knowledge Bridge ← HWQ
```

## Database Schema (5 Tables)

### webhook_sources (7 configured)
```sql
id, name, display_name, hmac_header, hmac_algorithm, secret_ref,
rate_limit_rpm, rate_limit_burst, enabled, description
```
Sources: `dealsdesk`, `github`, `stripe`, `telegram`, `email`, `n8n`, `generic`

### webhook_routes (4 DealsDesk routes active)
```sql
id, name, source_id, match_event_types, match_payload, match_headers,
actions (jsonb), priority, enabled, description
```
| Priority | Route | Match | Actions |
|----------|-------|-------|---------|
| 100 | High-grade deals (A/A+) | `listing.graded` + grade IN ('A','A+') | n8n_webhook + alert + blocker |
| 90 | Vision GPU detected | `vision.analyzed` + gpu_detected=true | alert + blocker |
| 80 | Sale closed | `sale.closed` | revenue + n8n + alert |
| 50 | Pipeline stalled | `pipeline.stalled` | HWQ + alert |

### webhook_events (immutable log)
```sql
id, source_id, event_type, payload, headers, hmac_valid, received_at, processed_at
```

### webhook_dispatch_log (audit trail)
```sql
id, event_id, route_id, target, target_ref, status, response, attempts, last_attempt_at
```

### webhook_sync_state (polling checkpoints)
```sql
source_id, last_polled_at, cursor, status, error
```

## Integration with money_flow (Checkbooks)

When DealsDesk webhook fires:
1. **Grade event** → if A/A+, create `money_flow` income in `hardware_ecosystem`/`hw_disposition`
2. **Sale event** → create `money_flow` income in appropriate checkbook + `revenue_events`
3. **Vision GPU** → create `financial_blocker` for GPU procurement → auto-expense when funded
4. **Pipeline stall** → create `production_alert` → auto-reaction via n8n

### Auto-Expense Pattern (Financial Blockers → Money Flow)
```sql
-- When financial_blocker.funded = true
INSERT INTO money_flow (system, stream_group, transaction_type, amount, description, date, owning_agent)
VALUES ('hardware_ecosystem', 'hw_sourcing', 'expense', -125.00, 'Node Echo RAM 4x16GB', CURRENT_DATE, 'dealsdesk');
```

## n8n Integration

### Webhook Target Format
```json
{
  "target": "n8n_webhook",
  "url": "http://100.118.196.66:5678/webhook/dealsdesk-grade",
  "method": "POST",
  "headers": {"X-SBOS-Event": "dealsdesk.listing.graded"},
  "payload_template": "{...}"  -- Jinja2 template
}
```

### n8n Workflows to Create (Initiative 16)

| Goal ID | Workflow | Trigger | Description |
|---------|----------|---------|-------------|
| 1628 | Oliabo Outreach | Webhook + Cron | Send orchestrator, engagement, event funnel, goal rollup |
| 1623 | MSV Queue Manager | Cron (6h) | Replaces Redis bridge, queries PG directly |
| 1627 | Enrichment Pipeline | Webhook + Cron | MSV → Holehe → Social → Vera → Identity → Scoring |
| 1629 | Custom Search Engine | Webhook | Orchestrates HTTP search engine at port 9100 |
| 1631 | Production Tracker | Cron + Webhook | Visual auto-reactions for --fix-msv/oliabo/revenue |
| 1635 | HWQ Integration | Webhook | Boundary routing: simple→HWQ, complex→n8n |

### Deployment to Node Zero (Bare-Metal SQLite)

```bash
# Verify runtime
ssh root@100.118.196.66 'hostname; systemctl is-active n8n.service; test -f /root/.n8n/database.sqlite && echo "DB_EXISTS"'

# Import workflow (requires 3 tables: workflow_entity, workflow_history, shared_workflow)
sqlite3 /root/.n8n/database.sqlite "
INSERT INTO workflow_entity (id, name, active, nodes, connections, settings, versionId, createdAt, updatedAt, activeVersionId, nodeGroups)
VALUES ('...', 'DealsDesk Grade Handler', 1, '...', '...', '...', '...', datetime('now'), datetime('now'), '...', '[]');

INSERT INTO workflow_history (versionId, workflowId, authors, createdAt, updatedAt, nodes, connections, autosaved, nodeGroups)
VALUES ('...', '...', 'altair', datetime('now'), datetime('now'), '...', '...', 0, '[]');

INSERT INTO shared_workflow (workflowId, projectId, role, createdAt, updatedAt)
VALUES ('...', '<project-uuid-from-existing>', 'workflow:owner', datetime('now'), datetime('now'));
"

# Activate
curl -X POST -H "X-N8N-API-KEY: <key>" http://localhost:5678/api/v1/workflows/<id>/activate
```

## HWQ vs n8n Boundary (Critical)

| Task Type | Route To | Why |
|-----------|----------|-----|
| Single shell command | `high_volume_work_queue` (HWQ) | Atomic, no branching |
| Single SQL query | HWQ | Atomic, fast |
| Single HTTP request | HWQ | Atomic, stateless |
| Process script | HWQ | Bounded execution |
| Health check | HWQ | Periodic monitoring |
| **Conditional branching** | **n8n** | Needs visual logic |
| **Retry with backoff** | **n8n** | Native retry nodes |
| **Webhook endpoints** | **n8n** | RespondToWebhook nodes |
| **Multi-step state** | **n8n** | Workflow state machine |
| **Visual monitoring** | **n8n** | Execution history UI |

**Decision test:** "Could this be a single `task_type` row in `high_volume_work_queue`?" If yes → HWQ, not n8n.

## Deployment Phases

| Phase | Timeline | Deliverables |
|-------|----------|--------------|
| 1: Foundation | Week 1 | 5 tables, FastAPI skeleton, HMAC verify, 4 routes |
| 2: Push | Week 2 | n8n webhook dispatch, internal handlers, A2A dispatch, knowledge_bridge |
| 3: Pull/Sync | Week 3 | Polling sync cron (GitHub, Stripe), reconciliation, backfill |
| 4: Revenue | Week 4 | Revenue velocity tracking, budget gates, dashboard API |
| 5: Bidirectional | Week 5 | Hardware needs push from SBOS → DealsDesk, priority sync |

## FastAPI Gateway Code Structure

```
/opt/sbos/webhook-gateway/
├── main.py              # FastAPI app, /webhook/{source} endpoint
├── config.py            # Pydantic settings from env
├── models.py            # Pydantic models for events, routes
├── database.py          # AsyncPG pool, CRUD for 5 tables
├── hmac.py              # Verification per source
├── router.py            # Route matching engine (priority order)
├── dispatchers/
│   ├── __init__.py
│   ├── n8n.py           # POST to n8n webhook URLs
│   ├── internal.py      # Call internal handler functions
│   ├── a2a.py           # JSON-RPC 2.0 to A2A hub
│   ├── knowledge_bridge.py # INSERT into altair.knowledge_bridge
│   ├── hwq.py           # INSERT into high_volume_work_queue
│   └── alert.py         # Telegram/email alerts
├── handlers/
│   ├── dealsdesk.py     # Grade, vision, sale, pipeline handlers
│   ├── github.py        # PR, issue, release handlers
│   └── generic.py       # Catch-all
└── tests/
```

## Goals in SBOS (Initiative 15)

| ID | Goal | Priority |
|----|------|----------|
| 1636 | Deploy SBOS Universal Webhook Gateway on Node Echo | critical |
| 1637 | Node Echo Hardware Build & Procurement | high |

## Related Files

- `sbos-universal-webhook-gateway.md` — Full architecture document
- `sbos-dealsdesk-integration-plan.md` — DealsDesk-specific events/handlers
- `references/hwq-n8n-boundary.md` — Task routing boundary details
- `references/n8n-automations-initiative-2026-09.md` — Initiative 16 goals
- `node-echo-build-parts.md` — Node Echo hardware specs