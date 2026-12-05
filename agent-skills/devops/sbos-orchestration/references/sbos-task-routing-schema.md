# SBOS Task Routing — action_items Schema Fix

**Fixed:** 2026-08-10 by Altair, per Brian's correction.

## The Problem

The `action_items` table had `assigned_to TEXT DEFAULT 'brian'`. Every task submitted by any agent was auto-assigned to Brian. Brian called this out: "assigned to ME? i'm not an ai coding agent."

## The Fix

```sql
ALTER TABLE public.action_items ALTER COLUMN assigned_to DROP DEFAULT;
ALTER TABLE public.action_items ALTER COLUMN assigned_to SET DEFAULT NULL;
ALTER TABLE public.action_items ADD COLUMN IF NOT EXISTS worker_type TEXT;
```

- `assigned_to` now defaults to NULL (unassigned)
- `worker_type` column added for proper agent routing
- All 9 existing tasks unassigned from brian

## Correct Submission Pattern

```sql
INSERT INTO public.action_items (description, domain, priority, worker_type)
VALUES ('Fix SearXNG engine config', 'infra', 'now', 'altair');
```

**worker_type values:** altair, dealsdesk, oliabo-lead, seo-specialist, blog-specialist, vera, meghan-alpha, lyra, etc.

**Never use `worker_type='brian'`** unless it truly requires Brian's personal action. The Vera Gemini worker's improvement prompt now includes this guidance.
