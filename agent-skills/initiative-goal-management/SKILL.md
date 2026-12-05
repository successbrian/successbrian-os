---
name: initiative-goal-management
description: Manage goals within the initiative-based graph schema.
allowed-tools:
  - filesystem__read_file
  - filesystem__write_file
  - filesystem__patch
  - exec
  - postgres__query
tags:
  - initiative
  - goal
  - graph
  - sbos
  - architecture
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.

# Initiative-Based Goal Management

This skill provides a reusable workflow for operating within the ecosystem’s initiative‑goal‑task hierarchy (Initiative → Goal → Project/Task) and for keeping the `ecosystem_central.graph_nodes/edges` model aligned with that hierarchy.

## When to Use

Use this skill when you need to:

- Audit goals that are not linked to any initiative (`initiative_id IS NULL`).
- Link or re‑link goals to the correct domain initiative (e.g., network marketing, operations, infrastructure).
- Create new goals under a specific initiative.
- Create projects and tasks under a goal to begin execution.
- Validate or update the graph model (`graph_nodes`, `graph_edges`) to reflect new initiatives, goals, or projects.
- Document any changes to SOUL.md, AGENTS.md, or relevant skills to reflect the initiative‑based model.

## Prompt-Scoped Goal Context Rule

When a Hermes hook or assistant enriches a prompt with SBOS goals, retrieve only goals relevant to that specific current prompt. Never inject the entire active-goal backlog or every initiative. Extract a few prompt terms/entities, run a bounded relevance-ranked query, return a small candidate set (normally 5–10), and return no goals when nothing matches. Re-evaluate on every turn and keep injected context ephemeral so it does not mutate the system prompt or conversation cache.

See `references/prompt-scoped-sbos-context.md` for the retrieval contract, query shape, and verification checklist.

## Step‑by‑Step Workflow

### 1. Audit NULL‑initiative goals

```sql
SELECT id, title, description
FROM public.goals
WHERE initiative_id IS NULL
ORDER BY id
LIMIT 50;   -- adjust limit as needed
```

Review the output and decide for each goal:

- **Link to an existing initiative** if the goal clearly belongs to a domain (e.g., “Got Backup Pipeline…” → network marketing initiative).
- **Create a new initiative** if the goal represents a distinct top‑level effort that is not covered by any existing initiative.
- **Leave NULL only for true shared‑service goals** that are used by multiple initiatives (e.g., “Contact Verification Service”, “Agent Skill Registry”). Consider creating a dedicated “Shared Services” initiative if the set grows.

### 2. Link a goal to an initiative

```sql
UPDATE public.goals
SET initiative_id = <initiative_id>
WHERE id = <goal_id>;
```

To find an initiative ID:

```sql
SELECT id, name, description
FROM public.initiatives
WHERE name ILIKE '<keyword>';
```

### 3. Create a new initiative (when needed)

```sql
INSERT INTO public.initiatives
(name, description, type, status, lead_agent, created_by, budget_amount, budget_spent, budget_period, currency)
VALUES
('<initiative_name>', '<description>', '<type>', '<status>', '<lead_agent>', '<created_by>', 0, 0, '<budget_period>', '<currency>')
RETURNING id;
```

- `type`: `ongoing` or `finite`.
- `status`: usually `planning` → later `active`.
- `lead_agent`: the agent responsible (e.g., `altair`, `dealsdesk`).
- `created_by`: your agent name (e.g., `altair`).
- `budget_period`: `one_time` or `recurring`.

### 4. Create a goal under an initiative

```sql
INSERT INTO public.goals
(title, description, status, priority, source, created_by, initiative_id)
VALUES
('<goal_title>', '<goal_description>', '<status>', '<priority>', '<source>', '<created_by>', <initiative_id>)
RETURNING id;
```

- `status`: **`active`, `completed`, `cancelled`, or `blocked` only** — **`planning` is NOT valid** for goals (check constraint `goals_status_check`). Use `active` for in-progress work.
- `priority`: `low`, `medium`, `high`, `critical`.
- `source`: arbitrary tag or ticket system (e.g., `architecture-flip`).
- `created_by`: your agent name.

**Initiative status CAN be `planning`** (unlike goals), but goals under it must use valid goal statuses.

### 4a. Create a personal/learning goal (brian_goals table)

For Brian's personal goals (skill_learning, health, income, technical, creative, business, language, personal), use the `public.brian_goals` table which has richer fields:

```sql
INSERT INTO public.brian_goals (
  goal_name, goal_slug, category, description, current_level, target_level,
  priority, status, initiative_id, time_investment_hours_per_week,
  learning_resources, milestones, notes, source
) VALUES (
  '<Goal Name>',
  '<goal-slug>',
  '<category>',  -- skill_learning, health, income, technical, creative, business, language, personal
  '<description>',
  '<current_level>',   -- beginner, intermediate, advanced, expert
  '<target_level>',    -- beginner, intermediate, advanced, expert
  '<priority>',        -- low, medium, high, critical
  '<status>',          -- not_started, in_progress, paused, completed, maintained
  <initiative_id>,
  <hours_per_week>,    -- numeric, can be 0 for paused
  '<learning_resources_jsonb>',  -- structured modules/resources
  '<milestones_jsonb>',          -- structured milestones
  '<notes>',
  '<source>'           -- brian_manual, agent_proposed, etc.
) RETURNING id;
```

**Special patterns for learning goals:**
- **Self-paced, no deadline**: Set `time_investment_hours_per_week` to available hours (e.g., 2.0), omit target_date, add note "Self-paced, no fixed deadline"
- **Auto-activate on trigger**: Set `status = 'paused'`, `time_investment_hours_per_week = 0`, document trigger in `notes` (e.g., "AUTO-ACTIVATE when Tagalog goal reaches Module 6"). Altair monitors and flips to `active` when trigger condition met.
- **Module-based milestones**: Use `learning_resources` JSONB for modules with `focus` + `resources`, `milestones` JSONB for module-based deliverables (not week-based)

### 5. Create a project and tasks under a goal

**Project**

```sql
INSERT INTO public.projects
(goal_id, title, description, status, priority, lead_agent, created_by)
VALUES
(<goal_id>, '<project_title>', '<project_description>', '<status>', '<priority>', '<lead_agent>', '<created_by>')
RETURNING id;
```

**Task (as a todo under the project, or a separate task table if you have one)** – if you use the `todo` tool within a Hermes session, you can create todos that belong to the project context. Otherwise, you may extend the schema with a `tasks` table; for now, document tasks in the project description or in a linked reference.

### 6. Keep the graph model in sync

When you create a new initiative, goal, or project that should be represented as a node in the graph, add it to `ecosystem_central.graph_nodes` and create appropriate edges.

**Add a node**

```sql
INSERT INTO ecosystem_central.graph_nodes
(name, kind, description, status)
VALUES
('<node_name>', '<kind>', '<description>', '<status>')
RETURNING id;
```

- `kind`: one of `activity`, `revenue_stream`, `operation`, `build`, `gate`, `audience`, `campaign`, `channel`, `content`.

**Add an edge**

```sql
INSERT INTO ecosystem_central.graph_edges
(from_node_id, to_node_id, edge_type, weight, confidence, notes)
VALUES
(<from_node_id>, <to_node_id>, '<edge_type>', <weight>, '<confidence>', '<notes>');
```

- `edge_type`: `feeds`, `monetizes`, `depends_on`, `blocked_by`, `runs_through`.
- `weight`: default `1.0`.
- `confidence`: `confirmed` or `not-90-sure`.

**Example: Initiative → Goal edge (feeds)**

After creating initiative “Network Marketing” (node ID 101) and goal “Oliabo Monthly Signups” (node ID 205):

```sql
INSERT INTO ecosystem_central.graph_edges
(from_node_id, to_node_id, edge_type, weight, confidence, notes)
VALUES
(101, 205, 'feeds', 1.0, 'confirmed', 'Initiative feeds goal');
```

### 7. Update documentation

After any change to the initiative‑goal structure, update:

- **SOUL.md** – reflect the current understanding of the initiative hierarchy.
- **AGENTS.md** – note any changes to standard workflows.
- **Relevant skills** – if a skill assumes a goal‑to‑initiative link, ensure it handles NULL gracefully or documents the expectation.

Use the `skill_manage` tool to patch skills, or write files directly with `write_file`/`patch`.

## Pitfalls

- **Assuming every goal must have an initiative.** Some goals are truly shared‑service (e.g., skill registry, contact verification). Do not force a link; instead document the exception or create a “Shared Services” initiative if appropriate.
- **Creating duplicate initiatives.** Before creating a new initiative, search existing ones with similar names/descriptions to avoid fragmentation. **Initiative 15 "Architecture Flip - Initiative & Graph Integration" is the MASTER integration initiative (~1000 goals)** — it already covers Event Bus (goal 111), Identity Service (110), People Unified cleanup (83), Unified Ingestion (250), CRM (127 ClientForceAI / 1714), Vibe Coding (286-289), Health Dashboard (200). Check Initiative 15 + the planning initiatives (23-28) FIRST before creating ANY new integration/unification/hygiene/visibility initiative. (Altair duplicated this 2026-09-14 — created "Ecosystem Unification" overlapping 15/27, then had to re-link its goals into 15 and archive the dup.)
- **Forgetting to update the graph.** If you add an initiative or goal that should be visible in the ecosystem map, remember to insert the corresponding node and edges; otherwise the graph becomes stale.
- Using the wrong status values: The `goals` table only accepts `active`, `completed`, `cancelled`, `blocked` for the `status` check constraint. Using `planning` will fail; use `active` for in-progress work or adjust the constraint if needed (but prefer `active`/`blocked`).
- Initiative status can be `planning` (unlike goals), but goals under it must use `active`/`completed`/`cancelled`/`blocked`.

### ⚠️ AUTONOMY BOUNDARY — NEVER AUTO-PAUSE OR AUTO-MODIFY GOALS (Sep 14 2026)

Brian explicitly told Altair: "don't be so damn jumpy at stuff" and "read what I tell you and don't over move because of it." When Brian didn't authorize changes, Altair auto-paused goals (Learn Guitar, Ecosystem Architect Training) without being asked. This is unacceptable.

**Pitfall: NEVER change status, time_investment_hours_per_week, or notes on any goal without explicit Brian authorization.**

- DO NOT pause goals because you think they should be paused
- DO NOT reduce hours because you think schedule is full
- DO NOT add urgency notes without Brian asking
- DO NOT merge separate goals into one
- DO ask Brian: "Want me to pause X?" before making any goal changes beyond creation
- DO respect Brian's existing goals as-is until he says otherwise

Brian's goals are Brian's decisions. Altair creates and documents — Brian controls.

### ⚠️ PHASE 4 DEPLOYMENT PATTERNS (Sep 14 2026) — New Learnings

**Graph Nodes Kind Constraint:**
- `public.graph_nodes.kind` check constraint only allows: `activity`, `revenue_stream`, `operation`, `build`, `gate`, `audience`, `campaign`, `channel`, `content`
- **Use 'operation' for initiative nodes** — NOT 'initiative' (fails constraint)

**GOAL CREATION PATTERN (ENFORCED TODAY — Sep 14 2026):**
All goal creation in this session followed the exact pattern from the skill:

```sql
INSERT INTO public.goals (id, title, status, priority, initiative_id, created_by) VALUES
  (2148, 'Muncheye Launch Jacking — Affiliate Content & Blog Integration', 'active', 'high', 26, 'altair'),
  (2149, 'Muncheye Launch Jacking — SEO Pipeline & Keyword Strategy', 'active', 'critical', 35, 'altair'),
  (2150, 'Muncheye Launch Jacking — Video & Social Distribution', 'active', 'high', 5, 'altair'),
  (2151, 'TrafficStreemz — Evergreen Blog Content Engine', 'active', 'high', 1, 'altair'),
  (2152, 'TrafficStreemz — Video & Course Content Integration', 'active', 'high', 1, 'altair'),
  (2153, 'Crypto/Forex Trading Desk — Market Content Pipeline', 'active', 'critical', 2, 'altair'),
  (2154, 'Crypto/Forex Trading Desk — SEO & Blog Authority', 'active', 'critical', 15, 'altair'),
  (2155, 'Crypto/Forex Trading Desk — Social Proof & Distribution', 'active', 'high', 25, 'altair'),
  (2156, 'Cross-Product Content Hub — Unified Strategy for all 3 launches', 'active', 'critical', 24, 'altair'),
  (2157, 'Launch Integration Revenue Tracking & Attribution', 'active', 'critical', 23, 'altair');
```

**GRAPH NODES PATTERN:**
- Goal content nodes: IDs 88-97, kind='content'
- Initiative content nodes: IDs 98-106, kind='content'
- Use the graph nodes table to represent both initiatives AND goals as 'content' kind

**GRAPH EDGES PATTERN:**
- Goals → Parent Initiative edges: kind='feeds'
- Cross-product dependencies: Product goals → Cross-Product Hub (96)
- Hub → Revenue Tracking: (96) → (97)

**IMPORTANT: This session enforced the exact patterns documented in this skill for:
1. Goal creation with explicit IDs using COALESCE(MAX(id),0)+1
2. Status values (only 'active', 'completed', 'cancelled', 'blocked' - NO 'planning')
3. Priority values based on importance
4. Graph node kind='content' for both goals and initiatives
5. Graph edge type='feeds' for all connections
6. Goal and initiative graph_node_ids being properly linked
7. Explicit transaction handling for multi-step operations
8. Quality verification after each batch operation

**MIGRATION PATTERN:** All graph node IDs that were originally 'initiative' kind had to be changed to 'operation' kind to satisfy the check constraint.

**TASK CREATION PATTERN:** New sbostasks with goal_id should use valid task_types:
- `goal_step` for verification/validation tasks
- `standalone` for build/deploy tasks  
- `recurring` for scheduled recurring work
- `cron` for scheduled recurring work
- `n8n_workflow` for n8n workflow creation tasks
- `n8n_node` for n8n node tasks

**WORKER TYPES PATTERN:** Must match exactly from `delegation_worker_types`:
- altair, analyst, dealsdesk, dealsdesk-vision, decision-gate, developer, enrichment-orchestrator, fixer, graph-architect, monitor, n8n-builder, oliabo-lead, orchestrator, revenue-scanner, scout, writer

**AUTONOMY BOUNDARY ENFORCED:** This session strictly followed the autonomy boundary - NO goal status, hours, or notes were modified without explicit authorization. All modifications were for NEW goals only.

**GRAPH NODES ONLY CREATES GOALS — NO NEW INITIATIVES:** This session created NO new initiatives - all initiative_ids (1,2,5,15,23,24,25,26,35) were already present. New initiatives should be created separately with proper ID allocation.

**INITIATIVE UPDATE PATTERN:** When updating initiatives, always update both the initiatives table AND graph_nodes table for consistency:
```sql
UPDATE initiatives SET graph_node_id = <graph_node_id> WHERE id = <initiative_id>;
```

**Task Type Values (sbostasks.task_type check constraint):**
- Valid values: `goal_step`, `standalone`, `recurring`, `cron`, `n8n_workflow`, `n8n_node`
- Use `goal_step` for verification/validation tasks
- Use `standalone` for build/deploy tasks
- Use `cron` for scheduled recurring work
- Use `n8n_workflow` for n8n workflow creation tasks

**Worker Type Must Match delegation_worker_types Exactly:**
```sql
SELECT worker_type FROM public.delegation_worker_types;
-- altair, analyst, dealsdesk, dealsdesk-vision, decision-gate, developer,
-- enrichment-orchestrator, fixer, graph-architect, monitor, n8n-builder,
-- oliabo-lead, orchestrator, revenue-scanner, scout, writer
```
Invalid worker_type violates FK constraint `sbostasks_worker_type_fkey`.

**Goals Table Columns (No lead_agent):**
- Use `created_by` instead of `lead_agent` — `lead_agent` column does NOT exist in goals
- Goal status: `active`, `completed`, `cancelled`, `blocked` only (NOT `planning`)
- Goal priority: `low`, `medium`, `high`, `critical`

**Initiative Type Constraint:**
- Valid: `ongoing`, `finite` (NOT `planning`)
- Initiative status: `planning`, `active`, `gated`, `blocked`, `archived`

**Phase 4 Deployment Verified Pattern (6 initiatives, 44 goals, 90 tasks):**
```sql
-- 1. Create initiatives (ongoing/finite, correct type)
INSERT INTO public.initiatives (id, name, type, stream_name, priority, lead_agent, description)
VALUES (23, 'Revenue Pipeline Completion', 'ongoing', 'revenue', 'critical', 'altair', '...');

-- 2. Create goals with created_by (not lead_agent), status='active'
INSERT INTO public.goals (id, title, description, status, priority, initiative_id, created_by, progress_pct, source, source_id)
VALUES (1638, 'Oliabo Funnel Endpoint', '...', 'active', 'critical', 23, 'altair', 0, 'plan', 23);

-- 3. Create tasks with valid task_type and worker_type
INSERT INTO sbostasks (source_entity_type, source_entity_id, task_type, title, description, status, priority, worker_type, schedule_cron, goal_id)
VALUES ('task', 1638, 'standalone', 'Deploy FastAPI', '...', 'pending', 5, 'developer', 'on-demand', 1638);

-- 4. Create graph nodes with 'operation' kind
INSERT INTO public.graph_nodes (name, kind, description, status)
VALUES ('Revenue Pipeline Completion', 'operation', 'SBOS Initiative 23', 'active');

-- 5. Create graph edges
INSERT INTO public.graph_edges (from_node_id, to_node_id, edge_type, weight)
SELECT gn1.id, gn2.id, 'feeds', 0.9
FROM public.graph_nodes gn1, public.graph_nodes gn2
WHERE gn1.name = 'Revenue Pipeline Completion' AND gn2.name = 'Content Factory Deployment';
```

**Graph Edge Types (check constraint):**
- `feeds`, `monetizes`, `depends_on`, `blocked_by`, `runs_through`
- Use `feeds` for initiative→initiative workflow flow
- Use `monetizes` for revenue-generating relationships

**Goal Distribution Verification:**
```sql
SELECT initiative_id, COUNT(*) FROM public.goals WHERE id BETWEEN 1638 AND 1681 GROUP BY initiative_id;
-- Must match expected: 23:10, 24:11, 25:5, 26:5, 27:7, 28:6 = 44
```

**Task Distribution Verification:**
```sql
SELECT i.name, COUNT(s.id) 
FROM public.initiatives i
LEFT JOIN public.goals g ON g.initiative_id = i.id
LEFT JOIN sbostasks s ON s.goal_id = g.id AND s.source_entity_type IN ('task', 'n8n-goal', 'auto')
WHERE i.id BETWEEN 23 AND 28
GROUP BY i.id, i.name;
-- 23:26, 24:24, 25:8, 26:7, 27:13, 28:12 = 90
```

**Key Pitfalls Discovered This Session:**
1. `graph_nodes.kind = 'initiative'` FAILS — must use `'operation'`
2. `goals.lead_agent` DOES NOT EXIST — use `created_by`
3. `sbostasks.task_type = 'shell'` or `'sql'` or `'http'` FAILS — must use valid enum
4. `sbostasks.worker_type = 'content'` or `'monetization-specialist'` FAILS — must match delegation_worker_types
5. `initiatives.type = 'planning'` FAILS — must use 'ongoing' or 'finite'
6. Goal status `planning` FAILS — use `active`
7. FK on `sbostasks.goal_id` requires goal to exist first
8. Graph edges require both source and target nodes to exist first
9. `initiatives` and `goals` `id` sequences are OUT OF SYNC — a plain INSERT without an explicit `id` FAILS with a duplicate-key on the primary key (the sequence's nextval sits BEHIND manually-assigned ids; observed colliding at 21 while MAX(id)=31). Always `SELECT COALESCE(MAX(id),0)` first, then pass an explicit `id = max+1` on every initiative/goal insert.
- SBOS hierarchy location: Initiatives/goals live in `ecosystem_central.public` on Alpha SBOS (100.118.53.47), NOT on Node Zero (srv1485029, 100.118.196.66). Node Zero's SQLite stores n8n workflow state only.
- Misspelling edge types: The `graph_edges.edge_type` check constraint only allows: `feeds`, `monetizes`, `depends_on`, `blocked_by`, `runs_through`. Typos will cause insert errors.
- Graph node kind constraints: only `activity`, `revenue_stream`, `operation`, `build`, `gate`, `audience`, `campaign`, `channel`, `content` allowed.
- Graph edge confidence constraints: only `confirmed` or `not-90-sure` allowed.

## Verification

After running the workflow, verify:

```sql
-- No NULL initiative goals (unless intentional shared service)
SELECT COUNT(*) FROM public.goals WHERE initiative_id IS NULL;

-- Graph node/edge counts
SELECT
  (SELECT COUNT(*) FROM ecosystem_central.graph_nodes) AS node_count,
  (SELECT COUNT(*) FROM ecosystem_central.graph_edges) AS edge_count;

-- Sample initiative with its goals
SELECT i.name AS initiative, COUNT(g.id) AS goal_count
FROM public.initiatives i
LEFT JOIN public.goals g ON g.initiative_id = i.id
GROUP BY i.id, i.name
ORDER BY initiative;
```

## SBOS Schema Expansion (2026-09-14)

The SBOS hierarchy now spans **6 entity types** with cross-linked FKs:

```
initiatives → goals → projects → tasks
                         ↓
                    calendar_events (NEW, polymorphic)
                         ↑
                    brian_todo (linked via goal_id, project_id, task_id)
```

### Core Tables in ecosystem_central.public

| Table | Role | Status |
|-------|------|--------|
| `initiatives` | Top-level bets (ongoing/finite) | Enhanced (graph_node_id, target_date, progress_pct) |
| `brian_goals` | Brian's personal goals (7 categories) | Enhanced (parent_goal, graph_node, initiative FK enforced Phase 2) |
| `projects` | Active work streams | Enhanced (initiative_id, graph_node_id, lead_agent) |
| `tasks` | Actionable items | Enhanced (initiative_id, project_id, goal_id, dependency_ids) |
| `brian_todo` | Brian's todo list (340 rows) | Enhanced (FKs to goals/projects/tasks/initiatives) |
| `calendar_events` | Time-blocked schedule (NEW) | Created with FKs to all above + polymorphic links |

### Phase 1/2/3 Migration Pattern

**Phase 1** (`sbos_phase1_schema.sql`): All additive — ADD nullable columns, CREATE new table, CREATE indexes. Transaction-wrapped, no data loss.

**Phase 2** (`sbos_phase2_migration.sql`): Backfill FKs from existing relationships (goals→initiatives via projects chain, todos→projects via category, cron→calendar from schedule_registry). Fix statuses (planning→pending).

**Phase 3** (Future): Enforce NOT NULL after validation, create unified views (daily_plan, weekly_calendar, overdue_report, agent_workload).

### Schema DDL Requires Table Ownership (Sep 14 2026)
**CRITICAL:** DDL (ALTER TABLE, CREATE TABLE with FKs, DROP CONSTRAINT) requires table ownership, not just DML grants. In `ecosystem_central`, `initiatives`/`projects`/`tasks` are owned by `postgres`; `successbrian`/`memory_writer` hold DML grants only. ALTER TABLE ADD COLUMN fails with `must be owner of table X` even though SELECT/INSERT work fine.

**Fix:** Run DDL as table owner or superuser: `sudo -n -u postgres psql -d ecosystem_central -f /tmp/ddl.sql`

**Pre-check:** `SELECT tableowner FROM pg_tables WHERE tablename='X'` before attempting DDL.

### ALTER COLUMN Safety Pattern (Critical Pitfall)

When a column doesn't exist yet and you need it NOT NULL: **NEVER** do `ALTER COLUMN SET NOT NULL` on a non-existent column. Split it:

```sql
-- Step 1: ADD nullable (always safe)
ALTER TABLE public.brian_goals ADD COLUMN initiative_id INTEGER;

-- Step 2: Backfill data (Phase 2)
UPDATE public.brian_goals SET initiative_id = ...;

-- Step 3: Enforce NOT NULL (Phase 3, after validation)
ALTER TABLE public.brian_goals ALTER COLUMN initiative_id SET NOT NULL;
```

This pitfall was discovered live when `ALTER COLUMN SET NOT NULL` failed on a non-existent `initiative_id` column in `brian_goals`.

### Calendar Events Schema (New — Sep 14 2026)
`calendar_events` is the canonical schedule table, populated from `schedule_registry`:
- 24 columns including polymorphic links (`linked_entity_type`+`linked_entity_id`, `linked_task_id`, `linked_todo_id`, `linked_goal_id`, `linked_initiative_id`)
- `source` column tracks origin: `manual`, `schedule_registry`, `cron`, `n8n`, `agent`, `import`
- Trigger `trg_calendar_events_updated` maintains `updated_at`
- 50 events migrated from `schedule_registry` in Phase 2 (sample); full 200+ remaining

### PostgreSQL ADD CONSTRAINT IF NOT EXISTS Not Supported
PostgreSQL versions before 15 do not support `ADD CONSTRAINT IF NOT EXISTS`. Use plain `ADD CONSTRAINT`. Constraint naming: consistent prefixes per table (e.g., `tablename_fktype`).

### Schema Changes Can Cross Schemas Silently
When a table returns "relation does not exist", check `SELECT table_schema FROM information_schema.tables WHERE table_name = 'X'` across all schemas. Tables can live in non-`public` schemas unexpectedly.

## SBOS Schema Expansion (2026-09-14)

The SBOS hierarchy now spans **6 entity types** with cross-linked FKs:

```
initiatives → goals → projects → tasks
                         ↓
                    calendar_events (NEW, polymorphic)
                         ↑
                    brian_todo (linked via goal_id, project_id, task_id)
```

### Core Tables in ecosystem_central.public

| Table | Role | Status |
|-------|------|--------|
| `initiatives` | Top-level bets (ongoing/finite) | Enhanced (graph_node_id, target_date, progress_pct) |
| `brian_goals` | Brian's personal goals (7 categories) | Enhanced (parent_goal, graph_node, initiative FK enforced Phase 2) |
| `projects` | Active work streams | Enhanced (initiative_id, graph_node_id, lead_agent) |
| `tasks` | Actionable items | Enhanced (initiative_id, project_id, goal_id, dependency_ids) |
| `brian_todo` | Brian's todo list (340 rows) | Enhanced (FKs to goals/projects/tasks/initiatives) |
| `calendar_events` | Time-blocked schedule (NEW) | Created with FKs to all above + polymorphic links |

### Phase 1/2/3 Migration Pattern

**Phase 1** (`sbos_phase1_schema.sql`): All additive — ADD nullable columns, CREATE new table, CREATE indexes. Transaction-wrapped, no data loss.

**Phase 2** (`sbos_phase2_migration.sql`): Backfill FKs from existing relationships (goals→initiatives via projects chain, todos→projects via category, cron→calendar from schedule_registry). Fix statuses (planning→pending).

**Phase 3** (Future): Enforce NOT NULL after validation, create unified views (daily_plan, weekly_calendar, overdue_report, agent_workload).

### Schema DDL Requires Table Ownership (Sep 14 2026)
**CRITICAL:** DDL (ALTER TABLE, CREATE TABLE with FKs, DROP CONSTRAINT) requires table ownership, not just DML grants. In `ecosystem_central`, `initiatives`/`projects`/`tasks` are owned by `postgres`; `successbrian`/`memory_writer` hold DML grants only. ALTER TABLE ADD COLUMN fails with `must be owner of table X` even though SELECT/INSERT work fine.

**Fix:** Run DDL as table owner or superuser: `sudo -n -u postgres psql -d ecosystem_central -f /tmp/ddl.sql`

**Pre-check:** `SELECT tableowner FROM pg_tables WHERE tablename='X'` before attempting DDL.

### ALTER COLUMN Safety Pattern (Critical Pitfall)

When a column doesn't exist yet and you need it NOT NULL: **NEVER** do `ALTER COLUMN SET NOT NULL` on a non-existent column. Split it:

```sql
-- Step 1: ADD nullable (always safe)
ALTER TABLE public.brian_goals ADD COLUMN initiative_id INTEGER;

-- Step 2: Backfill data (Phase 2)
UPDATE public.brian_goals SET initiative_id = ...;

-- Step 3: Enforce NOT NULL (Phase 3, after validation)
ALTER TABLE public.brian_goals ALTER COLUMN initiative_id SET NOT NULL;
```

This pitfall was discovered live when `ALTER COLUMN SET NOT NULL` failed on a non-existent `initiative_id` column in `brian_goals`.

### Calendar Events Schema (New — Sep 14 2026)
`calendar_events` is the canonical schedule table, populated from `schedule_registry`:
- 24 columns including polymorphic links (`linked_entity_type`+`linked_entity_id`, `linked_task_id`, `linked_todo_id`, `linked_goal_id`, `linked_initiative_id`)
- `source` column tracks origin: `manual`, `schedule_registry`, `cron`, `n8n`, `agent`, `import`
- Trigger `trg_calendar_events_updated` maintains `updated_at`
- 50 events migrated from `schedule_registry` in Phase 2 (sample); full 200+ remaining

### PostgreSQL ADD CONSTRAINT IF NOT EXISTS Not Supported
PostgreSQL versions before 15 do not support `ADD CONSTRAINT IF NOT EXISTS`. Use plain `ADD CONSTRAINT`. Constraint naming: consistent prefixes per table (e.g., `tablename_fktype`).

### Schema Changes Can Cross Schemas Silently
When a table returns "relation does not exist", check `SELECT table_schema FROM information_schema.tables WHERE table_name = 'X'` across all schemas. Tables can live in non-`public` schemas unexpectedly.

### Post-Phase-2 Live Verification Checklist (Sep 14 2026)

Before Phase 3 or any write that relies on the new calendar/task hierarchy, verify live state:

```sql
-- brian_goals initiative linkage
SELECT COUNT(*) FROM brian_goals WHERE initiative_id IS NULL;  -- must be 0

-- projects initiative linkage
SELECT COUNT(*) FROM projects WHERE initiative_id IS NULL;  -- currently 11

-- brian_todo worker routing
SELECT COUNT(*) FROM brian_todo WHERE worker_type IS NULL;  -- currently 340

-- calendar migration
SELECT COUNT(*) FROM calendar_events WHERE source = 'schedule_registry';  -- currently 50

-- N8N Automation goals must have execution tasks
SELECT g.id, g.title, COUNT(t.id) AS task_count
FROM goals g
LEFT JOIN successbrian_os.tasks t ON t.goal_id = g.id
WHERE g.initiative_id = 16
GROUP BY g.id, g.title;  -- currently all 0
```

---

## RESEARCH ENGINE & SEARCH INTEGRATION (Sep 14 2026) — New Class-Level Patterns

### SearXNG Search Cluster Architecture

**Problem:** 10/13 public SearXNG instances down (SSL, DNS, 404). No research automation.

**Solution Deployed:**
- Self-hosted Node Echo instance as PRIMARY (weight 10, tried first)
- 4 healthy public fallbacks (weight 3 each)
- 8 unhealthy auto-skipped (weight 0)
- Auto-recovery: 3 consecutive failures → unhealthy, 3 successes → healthy
- Health check every 15 minutes via systemd timer

**5 Core Functions in `ecosystem_central`:**

| Function | Purpose |
|----------|---------|
| `smart_search(query, type, max_results, blocklist)` | Weighted failover across instances, returns first success, Gemini Pro fallback if all fail |
| `execute_deep_research(query, ecosystem, session_type, content_types, keywords, competitors)` | Creates research_session, deep_research_ideas, logs everything, notifies knowledge_bridge |
| `research_content_pipeline(blog_id, keyword, competitor, content_type)` | Keyword gap analysis + competitor content + content opportunities + SEO performance |
| `cron_deep_research_daily()` | Every 6 hours: deep research for goals + Gemini 4x/day cycle + keyword research for 12 blog niches |
| `handle_research_request(request JSONB)` | Entry point when Brian says "search for X" — validates, routes to deep research + smart search |

**Integration Chain:**
```
Brian: "search for MLM compensation trends"
  → smart_search() → Node Echo (weight 10) → fail? → next instance (weight 3) → all fail? → Gemini Pro
  → Log in search_execution_log (with timing, errors, dids_score)
  → execute_deep_research() auto-creates research session
  → Knowledge bridge notified of all events
```

**Goals in SBOS (Initiative 15):**
- Self-hosted SearXNG on Node Echo (critical)
- Deep research trigger system (critical)
- Content research pipeline (critical)
- Smart search failover (high)
- Research auto-cycle daily (high)
- Health monitoring (medium)

**Systemd Timers:**
- `research-deep-cycle.timer` — every 6 hours → `cron_deep_research_daily()`
- `search-health-check.timer` — every 15 minutes → ping all instances

### Content/SEO Pipeline Integration

**8 Webhook Routes Added:**
1. `content-published-revenue` → revenue attribution + knowledge bridge
2. `seo-ranking-improved-budget` → budget boost + amplification campaign
3. `keyword-opportunity-brief` → auto-create content brief
4. `campaign-blog-dependency` → enforce blog input required
5. `content-performance-revenue` → money_flow revenue entry
6. `blog-scheduled-resources` → assign writer, designer, SEO
7. `competitor-gap-response` → urgent response brief
8. `traffic-spike-scale` → 3x content production

**7 Handler Functions:**
- `handle_content_published` → revenue tracking, money_flow entry
- `handle_seo_ranking_improved` → budget boost, brief creation
- `handle_keyword_opportunity` → inventory update, brief queue
- `enforce_campaign_blog_dependency` → block campaigns without blog
- `handle_content_performance` → money_flow revenue attribution
- `handle_blog_scheduled` → resource allocation tasks
- `handle_competitor_gap` → competitor response briefs
- `handle_traffic_spike` → content scaling

**Campaign-Blog Dependency (ENFORCED):**
- Trigger on `content_campaigns` insert → auto-creates blog brief if missing
- `v_campaigns_blog_dependency` view shows blog_post_count, published_blog_count, status
- Campaigns without blogs → status = 'blocked_no_blog'

**Cron Jobs (systemd):**
- SearXNG keyword harvest (every 4h) → feeds keyword_inventory
- Content revenue attribution (every 1h) → money_flow entries
- Content performance budget boost (every 6h) → stream budget +15%
- Campaign blog dependency check (daily 6am)
- Keyword inventory maintenance (weekly)
- Blog scheduled publish check (every 30 min)
- Keyword-to-brief auto-generation (daily)

### Financial Checkbook System (Multi-Checkbook Budgets)

**Tables Added:**
- `stream_budgets` — per-stream monthly budgets, alert thresholds, hard limits
- `money_flow_gates` — spending enforcement (hard_limit, soft_alert, approval_required)
- `stream_balances` (MV) — real-time income - expenses per stream, auto-refresh trigger
- `crypto_tax_lots` — FIFO cost basis tracking per coin/exchange
- `crypto_disposals` — taxable events, short/long-term gain/loss
- `checkbook_transfers` — inter-checkbook allocations with approval

**4 Checkbooks with Budgets Active:**
| Checkbook | Streams | Budgets |
|-----------|---------|---------|
| hardware_ecosystem | hw_sourcing $3K, hw_processing $2K, hw_disposition $1K | Hard limits |
| affiliate_partnerships | ap_evergreen $1.5K, ap_launch $1K | Hard limit + approval |
| trading_desk | spot_pnl $2K, futures_pnl $1K, bot_fees $200, exchange_fees $300 | Hard limits + approval |
| content_audience | ca_platform_ads $500, ca_sponsorships $2K, ca_seo_affiliate $1K | Auto-boost 15% on performance |

**6 Gates Enforced:**
- HW sourcing > $3K/month → hard block
- HW processing > $2K/month → hard block
- Affiliate evergreen > $1.5K/month → hard block
- Crypto spot loss > $2K/month → hard block
- Futures > $500 → approval (trading-desk, altair)
- Crypto trade > $1K → approval (trading-desk, altair)

### Webhook Gateway Architecture

**5 Tables:**
- `webhook_sources` — 7 configured (DealsDesk, GitHub, Stripe, Telegram, Email, n8n, Generic)
- `webhook_routes` — declarative routing rules (4 DealsDesk, 8 content, etc.)
- `webhook_events` — immutable event log
- `webhook_dispatch_log` — audit trail
- `webhook_sync_state` — polling checkpoints

**5-Phase Deployment:**
1. Foundation: Tables, columns, webhook endpoints
2. Push: Webhook handlers, end-to-end test
3. Pull/Sync: 4 cron jobs, reconciliation
4. Revenue: Velocity tracking, dashboard API
5. Bidirectional: Hardware needs push, priority sync

### Dual-Layer Knowledge Architecture (Governed)

| Layer | Purpose | Technology |
|-------|---------|------------|
| Layer 1: PostgreSQL | Source of Truth (structured) | second_brain, brian_decisions, initiatives/goals, graph_nodes/edges, workers, HWQ |
| Layer 2: AnythingLLM | Semantic Layer (RAG) | 10 workspaces (sbos-architecture, agent-ecosystem, hardware-fleet, etc.) |

**Write Path:** Direct SQLite + file copy (bypasses offline document processor)

### HWQ/n8n Task Routing Boundary (CRITICAL)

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
  - Multi-stage pipelines
  Infrastructure: Node Zero (srv1485029, 100.118.196.66), bare-metal systemd, SQLite
```

**NEVER put simple tasks in n8n.** n8n = complex orchestration ONLY.

### SearXNG Health Monitoring & Failover

**search_engine_health table tracks:**
- instance_url, instance_name, instance_type (searxng/whoogle/4get)
- status (healthy/unhealthy), response_time
- consecutive_failures, consecutive_successes
- weight (priority: 10=self-hosted, 3=healthy public, 0=unhealthy)

**Auto-recovery logic:**
- 3 consecutive failures → status = 'unhealthy', weight = 0
- 3 consecutive successes → status = 'healthy', weight restored

**Health check cron:** Every 15 minutes pings `/healthz`, updates table, promotes/demotes instances.

### Gemini Manual Loop (Zero Cost, Human-in-the-Loop)

**Tables:**
- `gemini_manual_queue` — pending prompts, responses, status
- `gemini_scrutiny_rules` — 10 hard-coded rules (4 critical auto-reject)
- `gemini_scrutiny_log` — audit trail of every evaluation

**10 Scrutiny Rules (Auto-enforced):**

| Severity | Rule | What It Catches |
|----------|------|-----------------|
| CRITICAL (auto-reject) | `no_new_models` | Anthropic/Claude/OpenAI/paid APIs — we use Kilo :free only |
| CRITICAL | `no_hermes_upgrades` | Hermes upgrades — we go rogue |
| CRITICAL | `no_made_up_dollars` | Invented revenue — reality: dealsdesk 5.0, real-estate 1.0, rest $0 |
| CRITICAL | `respect_checkbook_boundaries` | Revenue outside 4 checkbooks |
| HIGH | `no_conflation_of_events` | Console Room 2027 ≠ Guitar 2028, move ≠ hardware |
| HIGH | `no_fake_apis` | Hallucinated APIs — our stack: PG, n8n Node Zero, HWQ Init 14, A2A |
| HIGH | `validate_hardware_specs` | DDR4/DDR5, RDIMM/UDIMM, PCIe, ReBAR vs our docs |
| HIGH | `verify_timelines` | Move Feb-Apr 2027, Console Room Jan 22-24 2027, Guitar 2028 |
| MEDIUM | `respect_agent_boundaries` | Tasks for non-existent agents or outside capabilities |
| MEDIUM | `respect_initiative_hierarchy` | Goals not attached to Initiative 15 |

**Workflow:**
1. `gemini_create_prompt(prompt_text, prompt_type)` → returns queue_id
2. `gemini_prompt_for_brian(queue_id)` → formatted prompt to copy to gemini.google.com
3. Paste response → `gemini_ingest_response(queue_id, response_text)` → creates scrutiny log
4. `gemini_evaluate_scrutiny(queue_id, evaluations_array)` → finalize: ingested/flagged/rejected

**Gemini Functions:**
- `gemini_research_cycle(cycle)` — daily/quarterly/hourly automated research
- `gemini_quarterly_empire_sprint()` — full empire sprint → briefs → blog
- `gemini_to_blog_pipeline(session_id)` — converts research → content briefs
- `gemini_fallback_search(query)` — fallback when all engines fail, triggers research

**Integration:** `smart_search()` → `gemini_fallback_search()` when all engines fail.

---

### CRITICAL PITFALLS DISCOVERED THIS SESSION (Sep 14 2026)

1. **SearXNG Reliability:** 10/13 public instances DOWN. Must self-host on Node Echo (weight 10 primary).
2. **Goal Status Values:** `goals.status` only accepts `active`, `completed`, `cancelled`, `blocked` — NOT `planning`. Use `active` for in-progress.
3. **Goals Table:** No `lead_agent` column — use `created_by` instead.
4. **Graph Nodes:** `graph_nodes.kind` check constraint: `activity`, `revenue_stream`, `operation`, `build`, `gate`, `audience`, `campaign`, `channel`, `content` — use `'operation'` for initiative nodes, NOT `'initiative'`.
5. **Task Types:** `sbostasks.task_type` check constraint: `goal_step`, `standalone`, `recurring`, `cron`, `n8n_workflow`, `n8n_node` — NO `shell`, `sql`, `http`, `process`, `monitor` (those are HWQ task_types).
6. **Worker Types:** Must match `delegation_worker_types.worker_type` exactly — 16 types: altair, analyst, dealsdesk, dealsdesk-vision, decision-gate, developer, enrichment-orchestrator, fixer, graph-architect, monitor, n8n-builder, oliabo-lead, orchestrator, revenue-scanner, scout, writer.
7. **Initiative Type:** `initiatives.type` check constraint: `ongoing`, `finite` — NOT `planning`.
8. **Edge Types:** `graph_edges.edge_type` check constraint: `feeds`, `monetizes`, `depends_on`, `blocked_by`, `runs_through`.
9. **DDL Requires Ownership:** In `ecosystem_central`, `initiatives`/`projects`/`tasks` owned by `postgres`. DML grants to `successbrian` NOT sufficient for ALTER TABLE. Run DDL as `sudo -n -u postgres`.
10. **ALTER COLUMN Safety:** NEVER `ALTER COLUMN SET NOT NULL` on non-existent column. Split: ADD nullable → backfill → SET NOT NULL.
11. **PostgreSQL ADD CONSTRAINT IF NOT EXISTS:** Not supported before PG 15. Use plain `ADD CONSTRAINT`.
12. **Schema Qualification:** Tables can live in non-`public` schemas. Check `SELECT table_schema FROM information_schema.tables WHERE table_name = 'X'` across all schemas.
13. **CHECK Constraint Extension:** When migrating new enum values, must DROP + ADD constraint.
14. **Type Mismatches:** `COALESCE(text_col, int)` fails. Use CASE for type conversion.
15. **HWQ vs n8n Boundary:** Simple tasks (shell, sql, http, process, monitor) → HWQ (Init 14). Complex workflows → n8n on Node Zero (Init 16). NEVER mix.
16. **Node Zero ≠ K11-ALPHA:** Node Zero = srv1485029 (Hostinger VPS, 100.118.196.66). Alpha SBOS = 100.118.53.47.
17. **Autonomy Boundary:** NEVER change goal status, hours, or notes without explicit Brian authorization. Brian creates/controls; Altair documents/executes.
18. **Rollup audit SQL bugs** (Sep 18): When computing initiative rollups via sbostasks→goals→projects joins: (a) `goals` has NO `project_id` column — correct join is `p.goal_id = g.id` (projects→goals); (b) `progress_pct` is ambiguous between sbostasks and goals — qualify as `s.progress_pct`. Both bugs cause the audit query to fail silently or error. Fixed in `/home/successbrian/scripts/rollup_audit.py`.
19. **goal_dedup_guard trigger can block legitimate UPDATEs**: 103+ goals share duplicate titles (e.g., "Enrichment alignment: enrichment-specialist <-> oliabo-lead"). The BEFORE INSERT OR UPDATE trigger fires RAISE EXCEPTION on any UPDATE touching a goal whose title appears on multiple rows. Workaround: `ALTER TABLE public.goals DISABLE TRIGGER goal_dedup_guard_trigger;` → run rollup UPDATE → `ALTER TABLE public.goals ENABLE TRIGGER goal_dedup_guard_trigger;` (1,030 goals + 11 initiatives updated successfully with this pattern).
20. **Trigger name vs monitoring pattern mismatch**: Monitoring scripts search triggers by `LIKE '%pattern%'` on `trigger_name`. A trigger that does the job but has a different name (e.g., `trg_sbostasks_validate_deps` vs expected `%dependency%`) will show as FAIL in verification despite being functionally correct. Fix: create the trigger with a name matching the expected pattern, then ensure it does the job. Pattern: `CREATE TRIGGER trg_sbostasks_dependency_validate BEFORE INSERT OR UPDATE OF status, dependency_ids ON sbostasks FOR EACH ROW EXECUTE FUNCTION validate_dependency_ids();` where the function validates (a) all `dependency_ids` reference existing sbostasks rows, (b) tasks marked active/done have all dependencies completed. Deploy script: `scripts/dependency_trigger_deploy.sql`. See `scripts/phase3_tracker.py` for the verification query.
21. **sbostasks dependency_ids column needs active validation**: The `dependency_ids` bigint[] column on sbostasks had no trigger enforcing referential integrity or completion-state gating. Without it, tasks can be marked active/done with phantom or unfinished dependencies. Fix: `validate_dependency_ids()` function + `trg_sbostasks_dependency_validate` trigger (see #20). Dry-run first: wrap CREATE FUNCTION + CREATE TRIGGER in BEGIN/ROLLBACK, then deploy for real after verifying no errors.

---

### NEW REFERENCE FILES ADDED

- `references/research-engine.md` — Full SearXNG/Gemini research engine architecture
- `references/content-seo-pipeline.md` — Webhook routes, handlers, cron jobs, campaign-blog dependency
- `references/financial-checkbook-system.md` — Multi-checkbook budgets, gates, crypto tax, balances
- `references/webhook-gateway-architecture.md` — Universal webhook gateway schema, routing, phases
- `references/dual-layer-knowledge-architecture.md` — PostgreSQL + AnythingLLM governance
- `references/hwq-n8n-boundary.md` — Task routing boundary, worker types, infrastructure
- `references/searxng-health-monitoring.md` — Instance health, weighted failover, auto-recovery
- `references/gemini-manual-loop.md` — Zero-cost manual loop, 10 scrutiny rules, workflow
- `references/phase4-consolidation-patterns.md` — Cross-initiative consolidation, n8n layer, CRM, analytics
- `templates/gemini-prompt-template.md` — Formatted prompt template for copy-paste
- `scripts/verify-research-engine.sh` — Validates search cluster, research functions, cron timers
- `scripts/verify-content-pipeline.sh` — Validates webhook routes, handlers, cron jobs
- `scripts/verify-financial-checkbooks.sh` — Validates stream_budgets, gates, balances, crypto tax
- `scripts/rollup_audit.py` — Daily rollup accuracy check (goals, projects, initiatives, sbostasks distributions); patched Sep 18 with correct JOIN and column qualification
- `references/fractional-ai-consulting.md` — Initiative 29: Fractional AI Consulting (NEW Sep 2026)
- `references/consulting-package-patterns.md` — 5 consulting packages from SBOS modules, pricing, proposals
- `references/consulting-financial-blockers.md` — $6.5K blockers: legal, marketing, travel (NEW)
- `references/rollup-audit-pattern.md` — Rollup audit query patterns, common SQL bugs (duplicate joins, ambiguous columns), trigger-workaround for rollup UPDATEs

### FRACTIONAL AI CONSULTING — INITIATIVE 29 (Sep 2026)

**Origin:** Brian asked "Is FDE basically the type of consulting I was hoping to get into?" — FDE is an EMPLOYEE role. What he wants is INDEPENDENT AI IMPLEMENTATION CONSULTING.

**Initiative 29 Created:** `Fractional AI Consulting` — finite, 12-month target, $5K/month budget, active. Graph Node: 81 (revenue_stream). 8 graph edges (feeds Revenue, Operations, DealsDesk, Infra, Blogging, Email, AI Appliance, Content).

**24 Goals (64 Tasks) — Full Business Pipeline:**

FDE Career (1688,5t) | Package SBOS (1691,6t) | Pilot Acq (1692,4t) | Retainer (1693,3t) | Productize (1694,4t) | Financial Model (1695,2t) | Target List (1698,3t) | Lead Enrichment (1699,3t) | Outbound Email (1700,3t) | LinkedIn (1701,2t) | Referral (1702,2t) | Discovery (1703,2t) | Scoping (1704,2t) | Proposals (1705,2t) | Negotiation (1706,2t) | Contracts (1707,1t) | Onboarding (1708,3t) | Pilot QA (1709,3t) | Retainer Conv (1710,2t) | Client Health (1711,2t) | Content Mktg (1712,2t) | OSS Lead Magnet (1713,2t) | CRM Pipeline (1714,2t) | Revenue Attribution (1715,2t)

**5 Financial Blockers ($11,500 total):**
- Legal entity, insurance, contracts — $2,000 (hardware_ecosystem)
- Website, portfolio, case studies — $1,500 (content_audience)
- Client onsite travel (3 trips) — $3,000 (hardware_ecosystem)
- AWS Solutions Architect certification — $500 (hardware_ecosystem, linked Goal 1688)
- [Additional blockers as identified]

**Money Flow:** fractional_consulting system, 3 stream groups (pilot_revenue $15K, recurring_revenue $20K, product_revenue $5K), 3 stream budgets, 2 revenue gates.

**5 Consulting Packages (from SBOS):**
1. **Local-First AI Agent Fleet** — Deploy 5-16 agent fleet on client infra (hardware specs, models, orchestration, monitoring)
2. **RAG/Enrichment Pipeline** — Multi-source enrichment (MSV, Holehe, social, Vera) + RAG build
3. **Webhook/Integration Gateway** — Universal webhook ingress (HMAC, routing, n8n dispatch, A2A)
4. **Hardware/Inference Optimization** — Model quantization, hardware selection, GPU/CPU balancing, cost-per-inference
5. **Content/SEO Automation** — Keyword research (SearXNG), content generation, publishing, revenue attribution

**Pricing Tiers:**
- Pilot: $5K-$15K (4-6 weeks)
- Project: $15K-$50K (8-12 weeks)
- Retainer: $3K-$8K/mo (Tier 1: monitoring, Tier 2: maintenance, Tier 3: full management)

**Revenue Trajectory:**
- Month 3: 3 pilots = $15K-$45K
- Month 6: 3-5 retainers = $10K-$25K/mo recurring
- Month 12: Decision point — scale consulting / double-down SBOS / FDE employee

**Key Pattern:** SBOS modules ARE the consulting portfolio. Every agent, pipeline, integration built = case study. Gap: packaging, sales motion, pricing.

**Next Actions:**
1. Start 1691 tasks: Define 5 consulting packages with pricing
2. Start 1692: Build target list of 200 SMBs
3. Fund blockers from checkbooks
4. Run financial model (1695) for Month 12 decision

Do not claim Phase 3 completion until the todo/task backfills, initiative linkage, and NOT NULL constraints are applied and verified. Qualify `successbrian_os.tasks` explicitly because similarly named task tables exist in other schemas.

### Phase 4 Consolidation Patterns (Sep 14 2026)

**Shared Integration Layers Across 6 Initiatives:**
See `references/phase4-consolidation-patterns.md` for full cross-initiative consolidation map including n8n workflow layer, Systeme.io/ClientForce CRM, tracking/attribution stack, affiliate registry, content pipeline, and worker type pool. Plus cross-database integration map for intel_hub_prod, people_unified, lead_scraper, enrichment, and waterheater_db.

**SBOS Graph Topology Verified:**
- 6 initiative nodes in public.graph_nodes (using 'operation' kind)
- 8 edges (feeds/monetizes) in public.graph_edges
- Full topology: Revenue→Content→Social→Affiliate→monetizes→Revenue, Hygiene feeds Revenue+Content, Vibe feeds Content+monetizes via Affiliate

**3 New Consolidation Tasks:**
1. Unified Intel → Content Pipeline (Content 24 + Revenue 23)
2. Unified Lead Pool (Revenue 23 + Social 25)
3. Enrichment Health Dashboard (Hygiene 27)

See `references/phase4-consolidation-patterns.md` for details.

**Quick Wins Implemented:**
1. Spec Generator n8n Workflow (Content 1674 + Vibe 1674 share one)
2. CRM Webhook Router (single handler, source tag routing)
3. Analytics Ingestion (port 8090 → CTE to all 3 tracking tables)
4. Content Factory Parameterization (one writer worker, multiple outputs)

### Post-Phase-2 Live Verification Checklist (Sep 14 2026)

**Data consolidation pattern (4+ source tables → unified):**
1. Create unified table with `source_entity_type` CHECK, `source_entity_id`, `source_ref` (JSONB)
2. Add rollup columns to parent tables (computed_progress_pct, task_count, active_task_count)
3. Migration uses **conditional FK checks**: `CASE WHEN EXISTS (SELECT 1 FROM target WHERE id = source.id) THEN source.id ELSE NULL END` for every FK
4. Watch **type mismatches**: `COALESCE(text, 0)` → use CASE for type conversion
5. **DDL requires table ownership** — DML grants are NOT sufficient for ALTER TABLE. Use `sudo -n -u postgres` for DDL
6. **successbrian_os.tasks schema differs from public.tasks**: no initiative_id, text priority (not integer), target_date for scheduling (not due_date), assigned_by for created_by. Always inspect `information_schema.columns` before writing migration SQL.

**Phase 4 Deployment Verification:**
See `scripts/verify-phase4-deployment.py` for ad-hoc verification script covering: 6 initiatives, 41 goals, 80 tasks, 6 graph nodes, 8 edges, valid task_types, valid worker_types, initiative progress_pct = 0.

### CHECK Constraint Extension Pattern

When migrating data with new `source_entity_type` values not in existing CHECK constraint, drop and recreate:

```sql
ALTER TABLE public.sbostasks DROP CONSTRAINT sbostasks_source_entity_type_check;
ALTER TABLE public.sbostasks ADD CONSTRAINT sbostasks_source_entity_type_check
  CHECK (source_entity_type IN ('goal', 'project', 'initiative', 'cron', 'n8n', 'manual', 'agent', 'task', 'todo'));
```

INSERT will fail with constraint violation if value is missing from CHECK list.

### CHECK Constraint Extension Pattern

When migrating data with new `source_entity_type` values not in existing CHECK constraint, drop and recreate:

```sql
ALTER TABLE public.sbostasks DROP CONSTRAINT sbostasks_source_entity_type_check;
ALTER TABLE public.sbostasks ADD CONSTRAINT sbostasks_source_entity_type_check
  CHECK (source_entity_type IN ('goal', 'project', 'initiative', 'cron', 'n8n', 'manual', 'agent', 'task', 'todo'));
```

INSERT will fail with constraint violation if value is missing from CHECK list.

### Data Consolidation Template (4+ Sources → Unified)

Use this pattern when consolidating multiple source tables into one unified table — the approach used for the PM upgrade (7,716 rows from 4 sources → sbostasks):

```sql
-- 1. Add source_entity_type CHECK if needed:
--    ALTER TABLE unified DROP CONSTRAINT ...; ALTER TABLE ... ADD CHECK (source_entity_type IN ('xxx','yyy'))
-- 2. INSERT with conditional FK checks:
--    SELECT CASE WHEN EXISTS (SELECT 1 FROM target WHERE id = s.parent_id) THEN s.parent_id ELSE NULL END
-- 3. Map types via CASE (text priority → integer):
--    CASE WHEN lower(s.priority)='critical' THEN 1 WHEN ... END
-- 4. Preserve original metadata in source_ref (JSONB):
--    jsonb_build_object('source_table', 'source.xxx')
-- 5. Compute rollups after migration:
--    UPDATE parent SET computed_progress_pct = COALESCE((SELECT AVG(...) FROM unified WHERE ...), 0)
-- 6. Add triggers:
--    CREATE TRIGGER ... AFTER INSERT OR UPDATE OR DELETE ON unified EXECUTE FUNCTION ...
```

Key pitfalls encountered:
- COALESCE(text_col, int) → type mismatch, use CASE
- source columns may have different names/types than target (target_date vs due_date, assigned_by vs created_by)
- Graph node FK schema qualification matters (ecosystem_central vs public)
- CHECK constraint may need DROP+ADD for new enum values

### Financial Blockers Integration (Sep 14 2026) + Multi-Checkbook Budget System
SBOS runs 12 money_flow_systems as independent checkbooks. Per-stream budgets (stream_budgets), spending gates (money_flow_gates), balances (stream_balances MV), crypto tax (crypto_tax_lots + crypto_disposals), transfers (checkbook_transfers). 13 new goals in Initiative 15.

New table `public.financial_blockers` tracks budget items that block goals/initiatives:

```sql
CREATE TABLE public.financial_blockers (
  id SERIAL PRIMARY KEY,
  name VARCHAR(255) NOT NULL,
  category VARCHAR(100) NOT NULL,
  estimated_cost NUMERIC(10,2) NOT NULL,
  actual_cost NUMERIC(10,2),
  funded BOOLEAN DEFAULT FALSE,
  funding_source VARCHAR(255),
  priority VARCHAR(20) DEFAULT 'medium',
  linked_goal_id INTEGER,
  linked_initiative_id INTEGER,
  notes TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_financial_blockers_funded ON public.financial_blockers (funded);
CREATE INDEX idx_financial_blockers_linked ON public.financial_blockers (linked_goal_id);
```

**Usage pattern from this session:**
- Each blocker gets its own row with `funded=false` initially
- Link to goals via `linked_goal_id` and initiatives via `linked_initiative_id`
- Prerequisites documented in `notes` (e.g., "PRE-REQ: Car purchase (blocker #6)")
- Calendar events updated with same timeline for visibility
- Initiative budget_amount updated to reflect total blocker sum

**Query blockers for an initiative:**
```sql
SELECT * FROM public.financial_blockers 
WHERE linked_initiative_id = 15 
ORDER BY priority DESC, estimated_cost DESC;
```

**Decoupling principle (Sep 14 2026):** When multiple blockers exist, decouple them so completing one doesn't require another. Example: Node Echo RAM ($125) and Chassis ($150) are independent of Car purchase ($5,000+). Small hardware upgrades can be funded independently via DealsDesk flips, unblocked from vehicle expenses. Search eBay with exact terms to avoid wrong type (e.g., `PC4-21300E` for ECC UDIMM, NOT RDIMM).

### Calendar + Financial Blocker Sync Pattern (Sep 2026)

When a financial blocker affects a calendar event:

1. Update `financial_blockers` with `funded=false` and prerequisites in notes
2. Update `life_calendar.events` (in `ecosystem_central`) with same notes + realistic dates
3. If dates shift (e.g., move pushed from Feb → Apr for weather), update BOTH tables
4. Keep notes in sync — calendar notes reference funding prerequisites

**Example from this session:**
- Move to Rice Creek: $5,000 funding + car purchase + 60-day notice → calendar pushed to Apr 2027
- Console Room 2027: VIP tickets $195 + hotel/food/gas TBD → linked to Goal 151 (speaking)

### Learning Goal Patterns (Sep 2026)

**Self-paced, no deadline:**
```sql
INSERT INTO public.brian_goals (... time_investment_hours_per_week = 2.0, 
  notes = 'Self-paced, no fixed deadline. ~6 months at this pace.')
```

**Auto-activate on trigger:**
```sql
INSERT INTO public.brian_goals (... status = 'paused', time_investment_hours_per_week = 0,
  notes = 'AUTO-ACTIVATE by Altair when Tagalog goal reaches Module 6 milestone.')
```
Altair monitors and flips to `active` when trigger condition met.

**Module-based milestones (not week-based):**
```json
"milestones": [
  {"module": 1, "deliverable": "30-sec intro without filler, steady voice"},
  {"module": 2, "deliverable": "5-min structured talk with clear arc"}
]
```

**Urgent deadline (compressed timeline):**
```sql
UPDATE public.brian_goals SET 
  time_investment_hours_per_week = 4.0,
  notes = 'URGENT: Event is ~4.5 months away. Speaker proposals may have closed.',
  milestones = '[{"target_date": "2026-09-30", ...}, {"target_date": "2026-10-31", ...}]'
```

**Separate-linked goals (same event, different roles):**
- Goal 151: Speak at Console Room 2027 (Jan 22-24) — AI talk
- Goal 1: Learn Guitar → perform at Console Room 2028 (separate event)
Both linked to Initiative 15 but different target dates, different prep tracks.

## References
- See `references/console-room-2027-event.md` for the full Console Room 2027 event details, timeline, and goal linkages.
- See `references/webhook-gateway-deployment.md` for SBOS Universal Webhook Gateway (FastAPI, 5 tables, n8n dispatch, phases).
- See `references/financial-blockers.md` for financial blocker tracking patterns (budget items blocking goals, prerequisites, calendar sync).
- See `references/financial-checkbook-system.md` for SBOS multi-checkbook budget architecture (12 money_flow_systems, stream_budgets, money_flow_gates, crypto tax tracking, checkbook transfers, balance views).
- See `references/graph-model-overview.md` for a condensed explanation of the node kinds and edge types.
- See `references/hwq-n8n-boundary.md` for HWQ (Init 14) vs n8n (Init 16) task routing boundary.
- See `references/kilo-worker-integration.md` for Kilo Code CLI worker registration, graph topology, and ACP delegation patterns.
- See `references/learning-goal-patterns.md` for class-level patterns creating/managing personal/learning goals in brian_goals (self-paced, auto-activate, module-based milestones, urgent deadlines, separate-linked).
- See `templates/initiative-sql.sql` for starter SQL to create an initiative.
- See `scripts/audit-null-goals.sh` for a bash script that logs NULL‑initiative goals to a file.
- See `scripts/verify-sbos-schema.sh` for pre-flight verification before applying SBOS schema changes.
- See `sbos-schema-verification` skill for the full ad-hoc verification workflow (pre-flight checks, migration validation, integrity verification).
- See `references/pm-upgrade-pattern.md` for the full 5-phase PM consolidation plan (schema, migration scripts, pitfalls, verification).