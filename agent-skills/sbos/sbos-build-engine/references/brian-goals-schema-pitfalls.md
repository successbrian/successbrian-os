# Brian Goals / Initiatives — Schema Pitfalls (ecosystem_central)

When creating SBOS goals/initiatives in the `ecosystem_central` database, three constraints bite
every first attempt (hit 2026-09-17):

- **`brian_goals.goal_slug` is NOT NULL.** Generate a lowercase-hyphen slug from the goal name
  (`re.sub(r'[^a-z0-9]+','-', name.lower()).strip('-')`). Forgetting it → NotNullViolation.
- **`brian_goals.category` has a CHECK constraint** allowing only 8 values: `skill_learning`,
  `health`, `income`, `technical`, `creative`, `business`, `language`, `personal`. A bare
  `'seo'`/`'infrastructure'`/`'integration'`/`'affiliate'` category violates it → CheckViolation.
  Map business intent to the closest of the 8 (e.g. keyword research → `business`, affiliate
  matching → `income`, input tools → `technical`, content routing → `creative`).
- **IDs are NOT auto-increment.** Always `SELECT max(id) FROM initiatives` (and from `brian_goals`)
  and insert an explicit id. The `initiative_id` FK must reference a real initiative row.
- `initiatives` columns of note: `id, name, description, type, status, priority, lead_agent,
  created_by, stream_name, target_date, success_metrics`. Status values: planning/active/archived.
- `brian_goals` columns: `goal_name, goal_slug, category, description, priority, status,
  initiative_id, parent_goal_id, source` (status: not_started/in_progress/paused/completed).

The old `public.initiatives`/`public.goals` in the `altair` DB do NOT exist — the real tables live in
the `ecosystem_central` database. `goal_system` and `sb_os` DBs have `goals` too but are
permission-denied for the `successbrian` user.
