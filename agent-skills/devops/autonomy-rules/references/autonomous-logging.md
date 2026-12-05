# Autonomous SBOS Logging

## Trigger
Use whenever an audit, inspection, or task discovers either:

1. A production issue, defect, schema mismatch, security problem, or broken integration.
2. A durable goal, project, or actionable task that belongs in SBOS.

## Issue logging
Write one ticket per distinct issue in `altair.issues` with:

- `issue_id` in the next `I-0NN` sequence
- exact file and line/function reference
- evidence and observed failure
- `priority` using `T1` through `T4`
- `tier_label` such as `infra`, `revenue`, `security`, or `data`
- `source_huddle` describing the audit/source
- `revenue_impact` when known
- `owner = 'altair'`
- `status = 'open'`
- `brian_decision_needed = false` unless a real Brian decision is required

Do not ask Brian before logging. Logging is the handoff to the autonomous fix pipeline.

## Goal/task logging
For a durable goal, use the existing initiative/goal hierarchy:

1. Select the existing `public.initiatives` row that owns the work.
2. Create or reuse `public.goals` under that initiative.
3. Create or reuse `successbrian_os.sbos_goals` for the operational goal.
4. Create `successbrian_os.sbos_projects` linked to the SBOS goal.
5. Create `successbrian_os.tasks` linked to both goal and project.

Use the live schemas and verify column names before writing. Default task routing:

- infrastructure, architecture, orchestration: `altair`
- code, DB schema, n8n workflows: `developer`
- system fixes and cron recovery: `fixer`
- monitoring and high-volume extraction: `monitor`
- research and prospect discovery: `scout`
- content and documentation: `writer`
- cross-system pipeline management: `orchestrator`

## Safety and verification
- Never invent an initiative, goal, project, or worker type. Query live SBOS first.
- Use idempotency guards where possible: search by title/slug before inserting.
- Verify every insert by reading the row back.
- Never claim an audit is complete until the ticket/task rows are verified in the database.
- When an issue is resolved, put the actual lesson in `altair.issues.resolution`; the closure trigger harvests it into `altair.second_brain`.

## Session-specific schema note
Verified live on 2026-09-13:

- `altair.issues.issue_id` is unique and uses `I-0NN`.
- `public.goals` links to `public.initiatives.initiative_id`.
- `successbrian_os.sbos_goals` is separate from `public.goals`.
- `successbrian_os.sbos_projects.goal_id` references `successbrian_os.sbos_goals.id`.
- `successbrian_os.tasks` has `goal_id` and `project_id`, but does not enforce foreign keys to the public goal/project tables.
- `public.agent_messages` uses `from_agent`, `to_agent`, and `body`.
- `public.system_operations_log` uses `timestamp`, not `created_at`.
- `altair.second_brain.tags` is `text[]`, not JSONB.
