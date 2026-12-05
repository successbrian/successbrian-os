# SecondBrain Schema (verified 2026-09-18)

Use these exact column names when querying `public.second_brain` in `altair` DB.
DO NOT guess column names — this table uses non-obvious names.

| Column | Type | Notes |
|--------|------|-------|
| id | integer | Auto-increment PK |
| topic | varchar | **NOT `title`** — Sep 18 2026: using `title` errors out |
| category | varchar | e.g. 'infrastructure', 'ecosystem', 'revenue' |
| content | text | Main body — use plain ASCII (emoji/variation selectors filtered by redis-cli security scan) |
| confidence | varchar | e.g. '95', '75' |
| source | varchar | e.g. 'ecosystem-analysis', 'session-log' |
| verification | varchar | 'true' / 'false' |
| confirmed_at | timestamp | When verified |
| expires_at | timestamp | NULL = never expires; max 90 days without Brian's approval |
| tags | ARRAY | e.g. ARRAY['infra','health-check','september'] |
| session_id | varchar | Session that created the entry |
| created_at | timestamp | Auto-set on insert |
| access_count | integer | Read counter |
| last_accessed_at | timestamp | Last read |
| last_reviewed_at | timestamp | Last reviewed |

**Common pitfall:** Using `title` instead of `topic` → ERROR: column "title" does not exist.
Always run `SELECT column_name FROM information_schema.columns WHERE table_name='second_brain'` before writing if unsure.
