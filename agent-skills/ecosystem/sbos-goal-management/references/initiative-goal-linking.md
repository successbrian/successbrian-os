# Initiative and Goal Linking in SBOS

## Overview
In SuccessBrian OS, the top‑level node is an **initiative** (table `public.initiatives`). Goals (`public.goals`) are children of initiatives via the foreign key `goals.initiative_id`. Projects and tasks would further extend the graph.

## Creating a New Initiative
```sql
INSERT INTO public.initiatives
  (name, description, type, status, lead_agent, created_by,
   budget_amount, budget_spent, budget_period, currency)
VALUES
  ('initiative name', 'description', 'ongoing'::text, 'active'::text,
   'altair', 'altair', 0, 0, 'one_time'::text, 'USD')
RETURNING id;
```

## Linking Existing Goals to an Initiative
Update the `initiative_id` column on the goals table:
```sql
UPDATE public.goals
SET initiative_id = <initiative_id>
WHERE <condition to select goals>;
```
Example: link all Oliabo‑related goals to the "network marketing" initiative (ID 13):
```sql
UPDATE public.goals
SET initiative_id = 13
WHERE title ILIKE '%oliabo%' OR title ILIKE '%got backup%' OR title ILIKE '%gotta have traffic%';
```

## Verifying Links
```sql
SELECT i.id AS initiative_id, i.name AS initiative_name,
       g.id AS goal_id, g.title AS goal_title
FROM public.initiatives i
JOIN public.goals g ON g.initiative_id = i.id
WHERE i.name = 'initiative name'
ORDER BY g.id;
```

## Best Practices
- Use descriptive, unique initiative names.
- Keep descriptions concise but complete enough to understand the initiative’s purpose.
- Set `lead_agent` to the agent primarily responsible (often `altair` for cross‑cutting initiatives).
- Budget fields can be updated later as actual spend occurs.
- After linking goals, run the relevant SBOS monitoring or health checks to ensure the new structure is picked up by dashboards and reports.

## Related Skills
- `sbos-orchestration` – daily orchestration for agent check‑ins and health monitoring.
- `sbos-project-harness` – gate‑managed projects that live under goals.
- `altair-workflow-discipline` – ask before changing, user decides.