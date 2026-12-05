# SBOS public-schema tables in ecosystem_central (verified Sep 16 2026)

The SBOS graph / goal / hardware tables live in `ecosystem_central.public` — NOT in
`altair.public`, and NOT in the `goal_system` or `sb_os` databases (both are empty/legacy;
`\l` lists them but they hold no usable SBOS data). Verified live via `\d` + information_schema.

## Table map (column names are authoritative — LLMs guess wrong ~80% of the time)

### public.goals
Columns: id, title (text), description, status, priority, source, source_id, created_by,
completed_at, created_at, updated_at, progress_pct, initiative_id (FK -> initiatives.id),
computed_progress_pct, task_count, active_task_count.
- Goal title is `title`, NOT `name`/`goal_name`.
- status IN ('active','completed','cancelled','blocked'); priority IN ('low','medium','high','critical').
- Referenced by: goal_metrics, projects (projects.goal_id), sbostasks (sbostasks.goal_id).

### public.initiatives
Columns: id, name (text), description, type ('finite'), status ('planning'|...), priority,
lead_agent, created_by, stream_name, budget_amount, budget_spent, budget_period, currency,
created_at, updated_at, graph_node_id (FK -> graph_nodes.id), target_date, progress_pct,
success_metrics (jsonb), computed_progress_pct, goal_count, active_goal_count.
- Initiative title is `name`, NOT `title`.
- **Asymmetry that bites:** goals use `title`, initiatives use `name`. A UNION query that
  selects `title` from both fails with "column title does not exist" on initiatives.

### public.graph_nodes
Columns: id, name (text), kind, description, status, created_at, updated_at.
- kind IN ('activity','revenue_stream','operation','build','gate','audience','campaign','channel','content').
- status IN ('active','gated','planning','blocked','archived').
- Unique index on lower(name).

### public.inv_builds — hardware nodes (specs are JSONB, NOT flat columns)
Columns: id, build_name (text), status, components (jsonb), cost, target_sale, tier,
target_customer_id, started_at, completed_at, listed_at, sold_at, sale_price, profit, notes,
spec_json (jsonb), build_stage, stage_history (jsonb), missing_components (jsonb),
component_status (jsonb), total_cost, profit_margin, updated_at, is_active_utility,
assigned_workloads (jsonb), daily_utility_value, eviction_notified, eviction_notified_at,
total_utility_value, utility_days_active.

- **CRITICAL: there is NO `name`, `make`, `model`, `cpu`, `ram_gb`, or `gpu` column.**
  The node identity is `build_name`; full specs (cpu/gpu/ram/form/power/network) live inside
  the `spec_json` jsonb blob. Guessing flat `cpu`/`ram_gb`/`gpu` columns costs 3+ round-trips.
- To find a node class (e.g. AOOSTAR mini PCs), filter on BOTH the name and the jsonb text:
  ```sql
  SELECT id, build_name, status, build_stage, spec_json
  FROM public.inv_builds
  WHERE build_name ILIKE '%aoostar%' OR build_name ILIKE '%gem12%'
     OR spec_json::text ILIKE '%aoostar%' OR spec_json::text ILIKE '%8845%' OR spec_json::text ILIKE '%6900%';
  ```
- `spec_json` example (Aoostar24-680M): `{"cpu": "AMD Ryzen 7 6850H (8C/16T, Zen 3+)",
  "gpu": "Radeon 680M (12 CUs, RDNA 2)", "ram": "24GB LPDDR5X-6400 (soldered)",
  "form": "Mini PC", "power": "120W DC brick", "oculink": "1x SFF-8612 PCIe 4.0 x4", ...}`.

## Second brain location

`public.second_brain` lives in the `altair` database (not `ecosystem_central`). Columns are
`topic`/`category`/`content` (NOT `title`), plus confidence, verification, tags (text[]),
source, confirmed_at, expires_at, session_id, created_at. Connect with `-d altair`.

## Lookup sequence for an unknown term/project ("what is X?")

When Brian references a term/tool/project with no context, search in this order (batched, fast):
1. `altair.public.second_brain` — `WHERE topic ILIKE '%X%' OR content ILIKE '%X%'`
2. `session_search(query="X")`
3. `web_search("X ...")` (be ready for the term to be a font/typo — ask if ambiguous)
4. SBOS graph tables in `ecosystem_central.public`: goals(title), initiatives(name), graph_nodes(name)
5. Hardware: `ecosystem_central.public.inv_builds` (build_name + spec_json::text)
6. If still unknown, answer the portion you DO know (e.g. the hardware/routing facts) and ask
   ONE clarifying question — do not fabricate a meaning for the term.

Connection: `psql -h /var/run/postgresql -U successbrian -d ecosystem_central` (or `-d altair`
for second_brain).
