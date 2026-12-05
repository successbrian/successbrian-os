# Startup Ritual Table Gaps — Sep 16 2026

## Problem
SOUL.md and AGENTS.md both list database tables in the session startup ritual that DO NOT EXIST in the altair database. Querying them produces "relation does not exist" errors, wasting session startup time.

## Phantom Tables

| Referenced In | Table Name | Schema | Exists? | Actual Equivalent |
|---------------|-----------|--------|---------|-------------------|
| SOUL.md, AGENTS.md | `public.second_brain_active` | public | **NO** | Query `public.second_brain` directly with `WHERE expires_at > now()` |
| SOUL.md, AGENTS.md | `public.recheck_registry` | public | **NO** | Check `public.second_brain` expiry dates manually |
| AGENTS.md | `altair.knowledge_bridge` | altair | **NO** (wrong schema) | `public.knowledge_bridge` (owner: altair) |
| SOUL.md, AGENTS.md | `altair.question_engine` | altair | **NO** (wrong schema) | `public.question_engine_backup` (owner: successbrian) |
| SOUL.md | `successbrian_os.high_volume_work_queue` | successbrian_os | **NO** (schema absent) | Check `ecosystem_central` or confirm schema location |
| Multiple | `fix_registry` | (any) | **NO** in all DBs | Lyra/Mavity health check crash — does NOT exist in altair, leads_db, or ecosystem_central |

## Corrected Startup Queries (use these)

```sql
-- Instead of: SELECT * FROM public.second_brain_active;
SELECT * FROM public.second_brain WHERE expires_at > now() ORDER BY confirmed_at DESC;

-- Instead of: SELECT * FROM public.recheck_registry WHERE next_check <= now();
-- No direct equivalent; check second_brain entries approaching expiry:
SELECT topic, expires_at FROM public.second_brain WHERE expires_at <= now() + INTERVAL '1 day';

-- Instead of: SELECT * FROM altair.knowledge_bridge;
SELECT * FROM public.knowledge_bridge WHERE target IN ('altair','all') ORDER BY created_at DESC LIMIT 20;

-- Instead of: SELECT * FROM altair.question_engine_backup;
SELECT * FROM public.question_engine_backup WHERE answered_at IS NULL ORDER BY created_at;
```

## Discovery Context
Found during Altair session startup 2026-09-16 21:47 CDT. Both SOUL.md and AGENTS.md contain identical phantom references, suggesting they were written together or copied. The `fix_registry` table was first reported missing by Mavity Watchdog at 2026-09-15 21:45 CDT (Lyra health check crash).

## Open Question
Should `public.second_brain_active` and `public.recheck_registry` be created as views wrapping the actual queries? This would fix the ritual without editing docs. Needs Brian's decision.