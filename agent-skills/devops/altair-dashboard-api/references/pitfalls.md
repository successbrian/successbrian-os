# Key Pitfalls & Workarounds

## 1. JSONB from asyncpg returns strings
**Symptom:** Pydantic validation error: `Input should be a valid dictionary [type=dict_type, input_value='{"searxng": "active"...', input_type=str]`

**Root cause:** asyncpg returns JSONB columns as JSON strings, not Python dicts.

**Fix:** In `get_ceo_decisions` and `get_ceo_decisions_by_date`:
```python
for r in rows:
    d = dict(r)
    if isinstance(d.get('metrics'), str):
        d['metrics'] = json.loads(d['metrics'])
    results.append(models.CEODecision(**d))
```

## 2. AnythingLLM column names are camelCase
**Symptom:** `asyncpg.exceptions.UndefinedColumnError: column wd.workspace_id does not exist`

**Root cause:** AnythingLLM uses camelCase: `workspaceId`, `createdAt`, `docId`, `filename`, `metadata`.

**Fix:** Use quoted identifiers in SQL:
```sql
SELECT wd."workspaceId", wd."createdAt", wd."docId", wd."filename", wd."metadata"
FROM workspace_documents wd
JOIN workspaces w ON wd."workspaceId" = w.id
```

And in Python model:
```python
class SearXNGIntel(BaseModel):
    workspace_id: Optional[str] = None  # maps to "workspaceId"
    document_id: Optional[str] = None   # maps to "docId"
```

## 3. People.people table is 205M rows
**Symptom:** `TimeoutError` on queries filtering `enriched_at` or `DATE(enriched_at)`.

**Root cause:** No index on `enriched_at` (4096 rows/sec scan rate on 205M = 14+ hours).

**Fix:** Use `people.tasks` table instead — it tracks enrichment task completions:
```sql
SELECT DATE(completed_at), COUNT(*)
FROM people.tasks
WHERE task_type IN ('enrich', 'msv_enrich', 'vera_enrich', 'holehe_enrich', 'maigret_enrich')
  AND status IN ('completed', 'done')
  AND completed_at IS NOT NULL
  AND completed_at >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY DATE(completed_at)
ORDER BY date DESC;
```
This has proper indexes and completes in milliseconds.

## 4. SearXNG intel is split across two sources
**Symptom:** Incomplete intel feed — only shows knowledge_bridge OR AnythingLLM.

**Root cause:** Intel lives in two places:
- `ecosystem_central.altair.knowledge_bridge` (sender-based: lyra, qwen, searxng agents)
- `anythingllm.workspace_documents` (workspace-based: searxng, intel, research workspaces)

**Fix:** Query both, combine, sort by `created_at`:
```python
results = []
# KB
async with db.ecosystem_central() as conn:
    rows = await conn.fetch(GET_SEARXNG_INTEL_KB, limit, offset)
    for r in rows: results.append(models.SearXNGIntel(**dict(r)))
# AnythingLLM
async with db.anythingllm() as conn:
    rows = await conn.fetch(GET_SEARXNG_INTEL_AILLM, limit, offset)
    for r in rows:
        d = dict(r)
        if 'sender' not in d or not d['sender']:
            d['sender'] = 'anythingllm'
        results.append(models.SearXNGIntel(**d))
# Sort by created_at (handle string vs datetime)
results.sort(key=lambda x: (x.created_at if isinstance(x.created_at, str) else x.created_at.isoformat()), reverse=True)
return results[:limit]
```

## 5. Tunnel is ephemeral
**Symptom:** `ERR_CONNECTION_REFUSED` or 404 after tunnel restarts.

**Root cause:** Cloudflare quick tunnels (trycloudflare.com) have no uptime guarantee, no fixed URL persistence, restart on any network blip.

**Fix:** Use Railway for production:
```bash
railway up  # → https://altair-dashboard-api.railway.app (stable)
```
Or Fly.io / Render / any platform with persistent HTTPS.

## 6. Startup race swallows first inbound message
**Symptom:** Brian sends "hi", pending count drops 1→0, but no session appears, no reply.

**Root cause:** Gateway's Telegram poller connects and does initial `getUpdates` BEFORE the message handler is fully wired. The message is acknowledged (consumed) but never processed.

**Fix:** Always ask Brian to re-send after cold start. Or implement a small delay in the adapter before processing first batch.

## 7. Datetime comparison: offset-naive vs offset-aware
**Symptom:** `TypeError: can't compare offset-naive and offset-aware datetimes` when sorting combined results.

**Root cause:** KB returns timezone-aware datetime, AnythingLLM returns naive datetime (or string).

**Fix:** Normalize to ISO string for sorting:
```python
results.sort(key=lambda x: (x.created_at if isinstance(x.created_at, str) else x.created_at.isoformat()), reverse=True)
```

## 8. getUpdates returns JSON string for JSONB fields
**Symptom:** Same as #1 but for any JSONB column in any table.

**Fix:** Always check `isinstance(d.get('field'), str)` and `json.loads()` before passing to Pydantic models.