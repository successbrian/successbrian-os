# Ecosystem Financial Aggregation — Implementation Details

**Established Jul 26, 2026.** The ecosystem financial aggregator unifies financial data from DealsDesk and Oliabo Lead into a single tracking layer.

## Three-Layer Architecture

| Layer | Purpose | Key Tables/Sources |
|-------|---------|-------------------|
| **Aggregation Layer** | Reads from DealsDesk and Oliabo, normalizes data | `deal_pipeline`, `flip_ledger`, `budget_envelopes`, Oliabo CRM revenue tables |
| **Tracking Layer** | Fills in `monthly_cashflow` actuals, produces unified summaries | `monthly_cashflow` (targets exist, actuals populated), `financial_summary`, `cashflow_actuals` |
| **Delivery Layer** | Pushes Brian's financial picture to Brian via Telegram + A2A outbox | `successbrian_os.outbox`, Telegram bot, `successbrian-svc` |

## Scripts

### Financial Aggregator
- **Location:** `/home/successbrian/scripts/financial/aggregate_ecosystem_finances.py`
- **Systemd:** `ecosystem-financial-aggregator.service` (oneshot, enabled)
- **Cron:** `0 6 * * 1` (weekly Monday 6am)
- **Reads:** `flip_ledger`, `deal_pipeline`, `budget_envelopes`, `oliabo_leads`
- **Writes:** `ecosystem_financial_summary`, `cashflow_actuals`, `successbrian_os.outbox`
- **Pattern:** DELETE+INSERT upsert for `cashflow_actuals` (no unique constraint)
- **Pattern:** ON CONFLICT upsert for `ecosystem_financial_summary` (idempotent weekly runs)

### Project Manager Agent
- **Location:** `/home/successbrian/scripts/financial/project_manager.py`
- **Systemd:** `project-manager.service` (oneshot, enabled)
- **Cron:** `0 3,7,9,11,13,15,19,23 * * *` (8x/day)
- **Architecture:** Orchestrator calls 4 specialized workflow scripts in sequence
- **Scripts:**
  - `qa_tasks.py` — QA completed tasks for quality (LLM + heuristic fallback)
  - `create_tasks.py` — Create tasks from goals/projects (LLM + heuristic fallback)
  - `assign_tasks.py` — Assign pending tasks by priority (LLM + heuristic fallback)
  - `investigate_blockers.py` — Detect blockers, create research + performance tasks (LLM + heuristic fallback)
- **Every run does the same full cycle** — no build/review mode distinction
- **Reads:** `goals`, `projects`, `tasks`, `budget_envelopes`, `monthly_cashflow`
- **Writes:** `tasks` (new), `successbrian_os.outbox`, `system_operations_log`
- **Each script has its own systemd service** (qa-tasks, create-tasks, assign-tasks, investigate-blockers)

## Shared Data Layer

Both scripts share the same data layer:
- PM agent reads from `goals`, `projects`, `tasks`, `budget_envelopes`, `monthly_cashflow`
- Financial aggregator reads from `flip_ledger`, `deal_pipeline`, `oliabo_leads`, `budget_envelopes`
- Both write to `successbrian_os.outbox` for Telegram delivery
- Both log to `system_operations_log` in PostgreSQL

The PM agent's daily report includes financial metrics from the `ecosystem_financial_summary` table.

## Key DB Patterns

### `cashflow_actuals` — DELETE+INSERT Upsert
The table lacks a unique constraint on `(target_id, actual_month)`. ON CONFLICT upsert will fail. Use DELETE+INSERT pattern:
```sql
DELETE FROM cashflow_actuals WHERE target_id = X AND actual_month = Y;
INSERT INTO cashflow_actuals (target_id, actual_month, revenue, expenses, profit) VALUES (X, Y, ...);
```

### `monthly_cashflow` — View, Not Table
Cannot UPDATE directly. Populate by INSERTing into `cashflow_actuals`, then query the view.

### `system_operations_log` — Schema
Uses `subsystem`, `action_type`, `status`, `payload` columns — NOT `source_agent`, `log_level`, `component`, `message`, `details`. Always check schema before writing logging code.

### `remaining_amount` — Generated Column
Never UPDATE directly. It's computed from `monthly_amount - used_amount`. To change the remaining amount, update `used_amount` (deduct) or `monthly_amount` (add funds).

### `tasks` Table — No `task_type` Column
The `tasks` table has `worker_type` (not `task_type`). Multiple ALTER TABLE ADD COLUMN calls created duplicate column definitions in information_schema, but only `worker_type` is a real, queryable column. Always test with `SELECT * FROM tasks LIMIT 1` before writing queries.

### Dashboard Views (Data Layer for Future Site)

Five PostgreSQL views in `successbrian_os` schema serve as the data layer for a future frontend:

| View | Purpose | Key Columns |
|------|---------|-------------|
| `dash_financial` | Monthly targets vs actuals with envelope data | month, revenue_target, actual_revenue, pct_of_target, wc_realized |
| `dash_project_hierarchy` | Goals → Projects → Tasks tree | goal_id, project_id, task_id, goal_status, task_status |
| `dash_task_summary` | Task counts by status/priority/agent/worker | status, priority, assigned_to, worker_type, count |
| `dash_agent_health` | Outbox activity by source agent (24h) | source_agent, message_type, message_count, last_activity |
| `dash_ecosystem_financial` | Unified financial metrics by source | source, metric, value, period |

**Pattern:** Views are the API. The future site reads from these views. The PM agent writes to the underlying tables. Never write to views directly.