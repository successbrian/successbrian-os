# SBOS Action Items — Table Location & Insertion Pattern

## Location
**Database**: `leads_db` (NOT `sb_os`, NOT `ecosystem_central`)
**Table**: `public.action_items`

Discovered Sep 4 2026, 19:56 CDT during enrichment-service-monitor one-shot run.
The AGENTS.md heartbeat protocol says "INSERT into public.action_items" but does
not specify the database. Verified via `to_regclass('public.action_items')` across
all databases:

| Database | `public.action_items` exists? |
|---|---|
| `leads_db` | ✅ YES |
| `sb_os` | ❌ NO |
| `ecosystem_central` | ❌ NO |
| `people_unified` | ❌ NO |

> ⚠️ Prior session report `references/sep04-1749-monitor-run.md` incorrectly
> stated `ecosystem_central.public.action_items`. That reference has been
> corrected.

## Table Schema
```
action_items
├── id          integer  (auto-increment, PK)
├── worker_type varchar(50)  NOT NULL  — e.g. 'altair'
├── priority    integer          — 1=critical, 3=low (default 3)
├── category    varchar(50)  — e.g. 'monitoring', 'maintenance', 'improvement'
├── title       varchar(255)
├── description jsonb          — structured details as JSON
├── status      varchar(20)  — 'open' (default) or 'resolved'
├── created_at  timestamp       — defaults to now()
└── updated_at  timestamp       — defaults to now()
```

## Insert Pattern
```sql
-- Connect to leads_db (not sb_os, not ecosystem_central)
psql -h 127.0.0.1 -d leads_db

INSERT INTO public.action_items
  (worker_type, priority, category, title, description, status)
VALUES
  ('altair', 3, 'monitoring', 'Enrichment monitor heartbeat - Sep 4',
   '{"services_monitored": 37, "restarts_performed": 0, "vera_enricher_status": "inactive_by_design"},'resolved');
```

## SBOS Agent ID Access
The `sb_os.public.agents` table is **not accessible** to the `successbrian`
psql user (returns `permission denied for table agents`). To retrieve altair's
agent_id, use the A2A hub (`rpc.discover` / `agents/list`) instead of querying
sb_os directly.

## AGENTS.md Heartbeat Sequence (Sep 4 2026 verified)
1. Check A2A hub — `rpc.discover` for methods, `agents/list` for roster
2. Surface unanswered ref tags — `python3 /home/agents/workspace/ref_tags.py surface --important`
3. Read SOUL.md / USER.md / MEMORY.md
4. Run the monitoring task
5. Write action_items to `leads_db.public.action_items`
6. Post status to A2A — `message/send` to meghan-alpha
7. Log heartbeat to `sb_os.public.heartbeat_runs` (requires elevated access; altair can write action_items to leads_db as the observable proxy)

## Cross-References
- `references/a2a-hub-endpoint-discovery.md` — A2A method inventory and params
- `references/sep04-1749-monitor-run.md` — session report (corrected action_items DB)
