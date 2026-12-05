# HWQ/n8n Task Routing Boundary (CRITICAL)

## The Boundary

```
SIMPLE TASKS → successbrian_os.high_volume_work_queue (Initiative 14/Operations)
  - shell: echo, ls, df, scripts
  - sql: single SELECT/INSERT/UPDATE
  - http: single curl/GET/POST
  - process: /opt/scripts/backup.sh
  - monitor: health checks, metric collection
  Worker: gamma-worker-K11-ALPHA-31386 (active)

COMPLEX WORKFLOWS → n8n on Node Zero (Initiative 16/N8N Automations)
  - Conditional routing, branching
  - Retry with exponential backoff
  - Webhook endpoints (resume URLs)
  - Visual execution monitoring
  - Multi-stage pipelines (MSV → Holehe → Social → Vera → Identity → Scoring)
  - Time-zone gated sends with tracking pixel injection
  Infrastructure: Node Zero (srv1485029, 100.118.196.66), bare-metal systemd, SQLite
```

**NEVER put simple tasks in n8n.** n8n = complex orchestration ONLY.

## Decision Test
Before building an n8n workflow, ask: "Could this be a single `task_type` row in `high_volume_work_queue`?" If yes → HWQ, not n8n.

## N8N Automations Initiative (ID 16) — 10 Goals

| ID | Title | Priority | Scope |
|----|-------|----------|-------|
| 1628 | Oliabo Email Outreach Orchestration | critical | WF1-4: Send Orchestrator, Engagement, Event Funnel, Goal Rollup |
| 1623 | MSV Queue Manager - Redis Replacement | high | n8n replaces Redis bridge for MSV enrichment |
| 1627 | Multi-Source Enrichment Pipeline | high | n8n orchestrates MSV→Holehe→Social→Vera→Identity→Scoring |
| 1629 | Custom Search Engine Orchestration | high | n8n orchestrates HTTP search engine at port 9100 |
| 1631 | Production Tracker Auto-Reaction Workflows | high | Visual n8n for --fix-msv/oliabo/revenue + hourly/daily |
| 1635 | High-Volume Work Queue Integration | high | HWQ/n8n boundary, task_type taxonomy, routing |
| 1630 | Vera/MSV Special-Case Enrichment | medium | One-off edge-case enrichment |
| 1632 | Rural Freeze Prep Enhancements | medium | Extend 2-workflow dispatch system |
| 1633 | Agent Comms / A2A Hub Workflows | medium | Formalize 4 A2A workflows with retry/dedup |
| 1634 | Penny/ML Monitoring Workflows | medium | Consolidate Penny + model health/fallback |

## Graph Topology
Operations (2) → N8N Automations (53) → 10 goal nodes → Node Echo (64) → DealsDesk Vision Grader (65). All edges type 'feeds', weight 0.8-1.0.

## Worker Types (16 total - must match delegation_worker_types exactly)
altair, analyst, dealsdesk, dealsdesk-vision, decision-gate, developer, enrichment-orchestrator, fixer, graph-architect, monitor, n8n-builder, oliabo-lead, orchestrator, revenue-scanner, scout, writer