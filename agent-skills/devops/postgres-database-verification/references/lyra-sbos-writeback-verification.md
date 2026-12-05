# Lyra SBOS Writeback Verification — 2026-09-20

## Context
During Altair/Lyra/SBOS integration verification, `write_to_second_brain()` in `lyra_router.py` produced 0 entries in `public.second_brain` despite `route_issue()` / `route_batch()` appearing to succeed (returned `True` / `{'second_brain': 'ok'}`). The root cause was a PostgreSQL array-literal syntax mismatch between the code's `{tag}` format and the actual column type `ARRAY` (text[]).

## Verified Column Maps

### altair.public.second_brain (15 columns)
`id | topic | category | content | confidence | source | verification | confirmed_at | expires_at | tags | session_id | created_at | access_count | last_accessed_at | last_reviewed_at`

- **tags column type**: `ARRAY` (text[]). INSERT must use `ARRAY['t1','t2']::text[]` syntax. Bare `{t1,t2}` is a PostgreSQL literal for `record` type and will fail with `syntax error at or near "{"`.
- **confidence**: stored as `character varying`, not numeric. Use `'high'`/`'medium'`/`'low'` strings, not `0.95`.
- **INSERT must list every column explicitly**; do not rely on defaults for `confirmed_at` (no default — must be in column list or omitted from VALUES).

### ecosystem_central.public.knowledge_bridge (7 columns)
`id | source_agent | target_agent | message | urgency | created_at | resolved_at | resolved_by`

- Use `source_agent`/`target_agent`/`message`/`urgency` column names (NOT `sender`/`target`/`subject`/`body` which belong to `ecosystem_central.altair.knowledge_bridge`).

### ecosystem_central.altair.knowledge_bridge (8 columns)
`id | sender | target | subject | body | urgency | created_at | resolved_at | resolved_by`

- Use `sender`/`target`/`subject`/`body`/`urgency` column names.

## Verified INSERT Templates

### second_brain (altair DB)
```sql
INSERT INTO public.second_brain 
(topic, category, content, confidence, source, verification, expires_at, tags, created_at)
VALUES 
('lyra-issue-{category}', 'monitoring', '{content}', 'high', 'lyra_router', 'auto',
 NOW() + INTERVAL '30 days', ARRAY['{tag1}','{tag2}','lyra','auto-generated']::text[], NOW());
```

### knowledge_bridge (ecosystem_central DB)
```sql
INSERT INTO public.knowledge_bridge 
(source_agent, target_agent, message, urgency, created_at)
VALUES ('lyra', 'altair', '{message}', 'critical', NOW());
```

## route_batch writeback checks
After `route_batch()` returns, verify:
1. `SELECT COUNT(*) FROM public.second_brain WHERE source='lyra_router' AND created_at > NOW() - INTERVAL '5 minutes';` — should equal number of unique categories routed.
2. `SELECT id, topic, tags FROM public.second_brain WHERE source='lyra_router' ORDER BY id DESC LIMIT N;` — inspect tags contain the category name.
3. Check `result['second_brain'] == 'ok'` for each `route_issue()` call, but also confirm the row landed (the function returns True even when the SQL fails silently due to the array syntax bug).

## Pitfall (CRITICAL)
The `write_to_second_brain()` function wrapped its INSERT in try/except and returned `True` on success OR on failure (it caught the exception, printed to stderr, and returned `False` — but callers only checked truthiness of the return, not the actual row count). The fix was twofold:
1. Change `safe_tags = "{" + ... + "}"` to `safe_tags = "ARRAY[" + ... + "]::text[]"` in `lyra_router.py` line 145.
2. Change `return True` to `result = sb_query(...)` / `return result is not None` so callers get an honest signal.

## Reproduction
```python
import sys; sys.path.insert(0, '/home/unified_people_pipeline/pipeline')
from lyra_router import route_batch
result = route_batch(["MSV scraper msv-scraper@3 failed to restart (is failed)", "Disk at 95% used"], 999999)
# Then check: psql -h /var/run/postgresql -U successbrian -d altair -c "SELECT COUNT(*) FROM public.second_brain WHERE source='lyra_router';"
```
Expected: 2+ rows with tags containing `msv_scraper` / `disk_full`.

## Verified By
Altair, 2026-09-20 06:18 CDT. Method: psql queries + route_batch() test calls + systemctl status.