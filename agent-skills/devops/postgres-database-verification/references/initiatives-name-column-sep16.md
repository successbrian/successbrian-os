# `public.initiatives` Column Discovery (Sep 16 2026)

**Pitfall:** LLMs and scripts guess `title` for the initiative name column. The actual column is `name`.

```sql
-- WRONG: SELECT title FROM public.initiatives WHERE id=16;
-- CORRECT: SELECT name FROM public.initiatives WHERE id=16;
```

Same pattern applies to `public.goals` — always verify columns first.

**Verified columns for `public.initiatives`:**
- `id`, `name`, `description`, `type`, `status`, `priority`, `lead_agent`, `created_by`, `stream_name`, `budget_amount`, `budget_spent`, `budget_period`, `currency`, `created_at`, `updated_at`, `graph_node_id`, `target_date`, `progress_pct`, `success_metrics`, `computed_progress_pct`, `goal_count`, `active_goal_count`

**Quick check before any initiative query:**
```sql
SELECT column_name FROM information_schema.columns WHERE table_schema='public' AND table_name='initiatives' ORDER BY ordinal_position;
```
