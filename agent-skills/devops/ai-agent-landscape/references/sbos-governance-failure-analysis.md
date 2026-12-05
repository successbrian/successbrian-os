# SBOS Governance Failure Analysis — Session Findings (Sep 2026)

## Root Cause: Execution Layer Never Wired

The planning machinery (goals → projects → tasks → gates → harness) runs, but **no agent runtime picks up and executes tasks**.

## Evidence from Live DB Queries

| Layer | Status | Evidence |
|-------|--------|----------|
| **Agents** | Dead since May 2026 | All 11 registered agents: `last_heartbeat` = 2026-05-03, `current_load` = 0 |
| **Cron/daemon** | Running fine | 222+ Hermes cron + 20 systemd + 18 system-cron — infrastructure never stopped |
| **Task creation** | Active | 113 altair-created tasks in last 7 days |
| **Task execution** | Zero | 112 pending, 1 in_progress, **0 completed** |
| **Goals** | Stagnant | 55 active goals, all `monthly_actual = 0`, created April 2026 |
| **Projects** | Stalled | 4 projects (1 beta, 4 in_dev), none advancing |

## The Structural Gap

```
SBOS Planning Stack (works)          SBOS Execution Stack (missing)
─────────────────────────────         ──────────────────────────────
goals table (55 active)               →  agents table (11 registered, 0 alive)
projects table (4)                    →  NO runtime process per agent
tasks table (410 backlog)             →  NO claim/execute loop
gates table (18 gates)                →  NO budget enforcement
harness.py (runs 4x/day)              →  NO tool-call audit trail
                                      →  NO enforced RBAC (convention only)
```

## What Paperclip Has That SBOS Doesn't (4 Pillars)

| Paperclip Pillar | SBOS Status | Fix Required |
|------------------|-------------|--------------|
| **Budget enforcement** | Zero — runaway cron loops burn compute unchecked | `agent_budgets` table + watchdog pausing cron at limit |
| **Immutable audit trail** | `knowledge_bridge` = chat messages only, no tool calls | `agent_audit(agent_id, action, cost_usd, decision, timestamp)` |
| **Org chart + RBAC** | Convention only (Meghan=CEO, Altair=VP Infra) | `agent_roles` with scoped permissions + here.now dashboard |
| **Bring-your-own-agent** | **SBOS wins** — Hermes + OpenClaw + A2A IS the runtime | Keep; build control plane on top |

## The 3 Governance Features to Build (Not Adopt Paperclip)

Per ai-agent-landscape decision heuristic: **build on SBOS, don't adopt Paperclip**.

### 1. Budget Governor
- Table: `public.agent_budgets(agent_id, monthly_token_cap, monthly_usd_cap, current_tokens, current_usd, period_start)`
- Watchdog: runs every 5 min, pauses agent's cron jobs when cap hit
- Resets monthly; alert at 80%

### 2. Agent Audit Table
- Table: `public.agent_audit(agent_id, action, tool_name, cost_usd, decision, metadata_json, created_at)`
- Auto-populated by Hermes gateway middleware or agent-side hook
- Immutable (append-only); queryable for cost attribution + debugging

### 3. Org Chart + RBAC
- Table: `public.agent_roles(role, permissions_json, scoped_secrets_json, reports_to_role)`
- Roles: `ceo`, `vp_infra`, `vp_leads`, `vp_content`, `vp_ops`, `scout`, `enricher`, `builder`
- Single dashboard: `/home/successbrian/here-now/org-chart.html` (plain HTML, no PWA)
- Scoped secrets: each role only sees its Vault paths

## Why This Session's Data Matters

Previous assessments were theoretical. This session proved:
- The planning layer **creates tasks correctly** (harness runs, gates checked, tasks inserted)
- The infrastructure layer **runs correctly** (cron, systemd, A2A all healthy)
- The **execution layer is completely absent** — no heartbeat, no task pickup, no completion

The fix is narrow: wire the execution layer (agent runtimes + budget + audit + RBAC), not replace the stack.