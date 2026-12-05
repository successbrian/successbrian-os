# Saturday Deliberation System — REPLACED by Week-Long Distributed Coordination

**DEPRECATED:** The Saturday Pow Wow (8am-12pm CT Saturdays) has been replaced with a week-long distributed coordination system. See the main SKILL.md for the new architecture.

## Old Architecture (Deprecated)

The Saturday Pow Wow used a time-gated gate (`saturday_gate.py`) that silently exits outside the Saturday 8am-12pm CT window. This is no longer needed — the week-long coordination table is always active.

## New Architecture: Week-Long Distributed Coordination

Instead of a synchronous Saturday meeting, agents write to a shared `public.weekly_coordination` table throughout the week. The table is the conference room.

### Coordination Table Schema

```sql
CREATE TABLE public.weekly_coordination (
    id SERIAL PRIMARY KEY,
    week_start DATE NOT NULL,
    agent_name VARCHAR(100) NOT NULL,
    task VARCHAR(200) NOT NULL,
    status VARCHAR(20) DEFAULT 'pending',
    priority INTEGER DEFAULT 0,
    notes TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### Weekly Schedule

| Day | Action |
|-----|--------|
| Monday 9am | Altair writes weekly goals |
| Tuesday | Agents write progress, blockers, updates |
| Wednesday 9am | Mid-week check-in |
| Thursday | Active work — completed tasks |
| Friday 5pm | Week-end review |
| Saturday 10am | Altair reviews, produces summary |
| Sunday | Rest |

### Pitfall: Old Saturday Gate Still in Cron

The `saturday_gate.py` cron entry may still exist in Hermes profiles. It silently exits outside the Saturday window and does nothing useful now. Remove it from all profiles' cron jobs and rely on the week-long coordination table instead.

### Pitfall: Knowledge Bridge Schema Mismatch

When inserting into `altair.knowledge_bridge`, the column names must match the actual schema. The correct columns are:
- `id` (auto-increment)
- `sender` (not `from`)
- `target` 
- `subject`
- `body`
- `urgency` (must be one of: `routine`, `important`, `critical` — NOT `normal` or `high`)
- `created_at`
- `read_at`

**Common failure:** Using `urgency = 'normal'` or `urgency = 'high'` will violate the `knowledge_bridge_urgency_check` constraint. Always use `routine`, `important`, or `critical`.

**Common failure:** Using `sender` column with a value that doesn't match an existing agent name will cause foreign key violations if the column has a FK constraint.