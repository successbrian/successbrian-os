# DB Schema Quick Reference

Live schema checks for autonomous worker development. Run before writing any SQL.

## Critical Tables for Workers

### successbrian_os.tasks
- `assigned_to` — NOT NULL, must be a valid agent name
- `goal_id`, `project_id` — FK constraints, must exist
- `title` — varchar(200), keep under 150 chars
- `priority` — check constraint: critical/high/medium/low (lowercase)
- `status` — pending/in_progress/completed/cancelled
- `progress_pct` — integer 0-100

### successbrian_os.sbos_goals
- `priority` — check constraint: critical/high/medium/low (lowercase)
- `goal_name`, `goal_slug` — varchar(200)
- `owner_agent` — must match an active agent
- `category` — infrastructure/income/outbound/stalled_service/technical/business/ecosystem_maintenance/personal_income
- `status` — planning/active/paused/completed/archived

### successbrian_os.sbos_projects
- `goal_id` — FK to sbos_goals
- `project_name`, `phase` — varchar(200), phase 1-5
- `status`, `priority` — same constraints as goals

### altair.issues
- `issue_id` — varchar(20), must be unique
- `title` — varchar(200), keep under 150 chars
- `priority` — T1/T2/T3/T4/T5 (check constraint)
- `tier_label` — varchar(20), keep short
- `source_huddle` — varchar(10) (operations/strategy/technical)
- `revenue_impact` — varchar(10) (high/medium/low)
- `status` — open/in_progress/blocked/resolved/closed
- `owner` — altair/brian/agent-name
- `brian_decision_needed` — 'y'/'n'

### altair.second_brain
- `topic` — kebab-case identifier
- `category` — workflow/decision/incident/pattern/learning
- `confidence` — high/medium/low
- `source` — agent name
- `verification` — direct_query/inferred/hearsay
- `expires_at` — timestamp
- `tags` — array of text

## Key Checks Before Any INSERT

```sql
SELECT column_name, data_type FROM information_schema.columns
WHERE table_schema='successbrian_os' AND table_name='tasks' ORDER BY ordinal_position;

SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint
WHERE conrelid = 'successbrian_os.sbos_goals'::regclass;

SELECT * FROM altair.issues ORDER BY created_at DESC LIMIT 1;
```
