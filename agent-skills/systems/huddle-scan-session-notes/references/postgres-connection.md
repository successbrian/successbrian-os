# Postgres Connection Reference for Huddle Scans

Cron environment sets PGPORT=6432 but Postgres listens on 5432.

**Always use explicit connection params after cron-based scans:**

```bash
psql -h 127.0.0.1 -p 5432 -U successbrian -d ecosystem_central
# Or: env -u PGPORT -u PGPASSWORD psql -h 127.0.0.1 -p 5432 -U successbrian -d ecosystem_central
```

**Post-scan investigation** — when scan finds 0 upgrade potentials:

```sql
-- Check for stale pending items
SELECT id, source_agent, request_type, title, priority, status, created_at
FROM public.huddle_requests
WHERE status = 'pending' ORDER BY created_at DESC LIMIT 20;

-- High/critical items open >12h
SELECT * FROM public.huddle_requests
WHERE status = 'pending' AND priority IN ('critical','high')
  AND created_at < NOW() - INTERVAL '12 hours';
```

**Key facts:**
- `huddle_issues` table does NOT exist — all tracking via `huddle_requests`
- Column is `resolution_notes` not `resolution_note`
- Items >48h old invisible to agenda (pitfall #19 in parent skill)
- `postgres` role owns huddle_followups/huddle_schedule tables
