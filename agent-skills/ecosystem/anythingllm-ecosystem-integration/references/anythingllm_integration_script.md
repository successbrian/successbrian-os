# AnythingLLM Integration Script Reference

**Script**: `/home/agents/workspace/scripts/anythingllm_integration.py`

## Classes Overview

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `EcosystemQueryEngine` | Query ecosystem DB for RAG context | `execute(query_name)`, `get_context_for_question(question)` |
| `KnowledgePublisher` | Write to AnythingLLM workspace | `create_document`, `publish_daily_summary`, `publish_lesson_learned`, `publish_pattern` |
| `SelfLearningEngine` | Outcome analysis → pattern extraction | `run_full_analysis()`, `analyze_project_outcomes()`, `analyze_budget_patterns()`, `analyze_task_completion_patterns()` |
| `AnythingLLMEcosystemIntegration` | Orchestrates all three | `answer_question(question)`, `run_daily_learning()`, `publish_reconiliation_summary()` |

## 9 Allowed Queries

| Query | Description |
|-------|-------------|
| `budget_status` | All monthly budgets with carry-forward |
| `project_status` | All projects with status, priority, costs |
| `overdue_projects` | Projects past due date |
| `overdue_tasks` | Tasks past due date |
| `budget_health` | Budget with spent/remaining |
| `revenue_pipeline` | Revenue projects with launch_order |
| `hardware_assets` | All assets with specs |
| `recent_tasks` | Tasks created in last 7 days |
| `intel_targets` | Active MLM/crypto targets |

## Usage Examples

```python
# Question answering
integration = AnythingLLMEcosystemIntegration()
result = integration.answer_question("What is our budget status and are any projects overdue?")
print(result['context_sources'])  # ['budget_status', 'budget_health', 'project_status', 'overdue_projects', 'overdue_tasks']

# Self-learning
learner = SelfLearningEngine()
results = learner.run_full_analysis()
# results = {'lessons': [...], 'budget_patterns': [...], 'task_patterns': [...]}

# Full integration daily learning
integration = AnythingLLMEcosystemIntegration()
results = integration.run_daily_learning()
# Publishes daily learning summary to AnythingLLM
```

## Database Queries Reference

All queries use `ecosystem` schema with `successbrian` user.

### Budget Queries
```sql
-- budget_status
SELECT * FROM ecosystem.monthly_budget ORDER BY budget_month;

-- budget_health
SELECT budget_month, allocated_usd, carried_forward_usd, total_available_usd, spent_usd, remaining_usd
FROM ecosystem.monthly_budget ORDER BY budget_month;

-- Over-budget check
SELECT * FROM ecosystem.monthly_budget WHERE spent_usd > total_available_usd;
```

### Project Queries
```sql
-- project_status
SELECT name, project_type, category, status, priority, target_location, estimated_cost_usd, target_completion_date
FROM ecosystem.projects WHERE status != 'cancelled' ORDER BY priority, target_completion_date;

-- overdue_projects
SELECT name, target_completion_date, status, priority
FROM ecosystem.projects WHERE target_completion_date < CURRENT_DATE AND status NOT IN ('done','cancelled');
```

### Task Queries
```sql
-- overdue_tasks
SELECT t.name, t.due_date, t.status, p.name as project
FROM ecosystem.tasks t
LEFT JOIN ecosystem.projects p ON t.project_id = p.id
WHERE t.due_date < CURRENT_DATE AND t.status NOT IN ('done','cancelled');
```

### Revenue Pipeline
```sql
SELECT name, launch_order, status, estimated_monthly_revenue_usd, target_launch_date
FROM ecosystem.projects WHERE project_type = 'revenue' ORDER BY launch_order;
```

## Self-Learning Triggers

| Analysis | Trigger | Output |
|----------|---------|--------|
| Project outcomes | After project marked 'done' | Cost/timeline variance lessons |
| Budget patterns | Daily reconciliation | Spend rate >80% patterns |
| Task patterns | Daily reconciliation | Completion rate <50% by type/category |

## API Key Handling

- Set `ANYTHINGLLM_API_KEY` env var for production writes
- Without key: graceful degradation (mock responses for testing)
- Read-only queries work without API key

## Environment Variables
```bash
ANYTHINGLLM_URL=http://localhost:3000          # PORT 3000 — not 3001
ANYTHINGLLM_API_KEY=<set in env>              # Not required for SQLite write
WORKSPACE_SLUG=ecosystem-brain
DB_HOST=/var/run/postgresql
DB_USER=successbrian
DB_NAME=altair
```