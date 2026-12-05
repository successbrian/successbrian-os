# ecosystem_central schema facts (verified 2026-09-17)

Concrete pitfalls hit while creating Initiative #35 (SEO) + goals for the build-engine dogfood.

## DB locations
- initiatives/goals live in the **`ecosystem_central`** DATABASE — NOT altair's public schema.
  `public.initiatives` / `public.goals` do NOT exist (older skill notes are stale).
- `sb_os` and `goal_system` DBs are **permission-denied** for the successbrian user.
- Connect: `psql -h /var/run/postgresql -U successbrian -d ecosystem_central`.

## initiatives table
- Requires an explicit `id` — sequence is out of sync. Use `SELECT max(id)+1`.
- Columns: name, description, type (`ongoing`|`finite`), status (`planning`|`active`|`gated`|`blocked`|`archived`),
  priority (`critical`|`high`|`medium`|`low`), lead_agent, created_by, stream_name.
- Dedup guard triggers (`initiative_dedup_guard_trigger` / `goal_dedup_guard_trigger`) block exact-name
  duplicates (RAISE) and log near-duplicates (pg_trgm similarity > 0.6) to `duplicate_intake_alerts`.

## brian_goals table
- `goal_slug` is **NOT NULL** — generate a slug (lowercase, hyphens, <=80 chars). Missing slug -> NotNullViolation.
- `category` has a **CHECK constraint** — ONLY: `skill_learning`, `health`, `income`, `technical`,
  `creative`, `business`, `language`, `personal`. A raw value like `seo` raises CheckViolation.
  Map: `seo`->`business`, `infrastructure`->`technical`, `affiliate`->`income`.
- Links: `initiative_id` (-> initiatives.id), `parent_goal_id` (hierarchy), `source` (e.g. 'altair').

## Insert pattern (worked example)
```python
new_id = cur.execute("SELECT max(id) FROM initiatives").fetchone()[0] + 1
cur.execute("INSERT INTO initiatives (id,name,description,type,status,priority,lead_agent,created_by,stream_name) VALUES (%s,...)", (...))
cur.execute("INSERT INTO brian_goals (goal_name,goal_slug,category,description,priority,status,initiative_id,source) VALUES (%s,...)", (name, slug(name), 'business', ...))
```
