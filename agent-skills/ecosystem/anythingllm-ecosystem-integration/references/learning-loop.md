# Learning Loop — PostgreSQL Learnings → AnythingLLM (constantly learning)

The write-side of the "constantly learning" integration: pulls new learnings from the
scattered PostgreSQL learning tables and pushes them into AnythingLLM so Brian's knowledge
base grows. Idempotent via `public.knowledge_sync_log`.

## Script

`/home/agents/workspace/scripts/learn_loop.py` (also copied to `~/.hermes/scripts/learn_loop.py` for cron)

```
python3 learn_loop.py --dry-run   # show what would sync, no writes
python3 learn_loop.py             # sync new learnings to AnythingLLM
```

## Sources ingested (not-yet-synced rows)

- `public.agent_learnings`            — session lessons (id)
- `altair.agent_dreams`               — dream summaries, last 24h (id)
- `public.huddle_sessions`            — completed huddle summaries, last 24h (UUID id)
- `public.deliberation_agent_learnings` — deliberation learnings (id)
- `public.empirical_learning_ledger`  — learned_rules (hypothesis_id)

## Sync log (idempotency)

`public.knowledge_sync_log` (id, source_table, source_id TEXT, topic, anythingllm_doc_id,
synced_at, UNIQUE(source_table, source_id)). `source_id` is TEXT because
`huddle_sessions.id` is a UUID, not bigint.

## Upload mechanism

`POST http://localhost:3001/api/v1/document/raw-text` with `{textContent, metadata:{title}}`.
Auth: Bearer `<secret>` from the `api_keys` table in
`/home/successbrian/anything-llm/server/storage/anythingllm.db` (the `altair-upload` key).
Returns `{success, documents:[{id}]}`.

## Pitfalls (learned Aug 19, 2026)

1. **psql `|` delimiter mangles content** — any content containing `|` (e.g. "Deals: 8,816 | …")
   breaks `psql -F "|"`. Use JSON instead:
   `SELECT COALESCE(json_agg(t), '[]'::json)::text FROM (…sql…) t;` then `json.loads`.
   Never pipe-split multi-column content.
2. **source_id type** — mixed int/UUID ids across source tables → make the sync-log column TEXT
   and always quote it in INSERTs.
3. **raw-text upload ≠ embedded** — raw-text writes a file to the OLD custom-documents dir but does
   NOT embed into a workspace vector store (the dual-DB split). Learnings are persisted (grow the raw
   knowledge base) but not RAG-queryable until the dual-DB/embedding is fixed.
4. **Trailing semicolon in subquery** — when wrapping SQL in `FROM (…) t`, strip the trailing `;`.

## Cron (constantly-learning-loop, job 8c068af6ac79)

every 30m, `no_agent=true`, `deliver=local`, script `learn_loop.py` (relative to `~/.hermes/scripts/`).
Recurring requires schedule `"every 30m"` (NOT `"30m"` — that parses as a one-shot "once in 30m") plus
`repeat=0` for forever. Absolute script paths are rejected; the script must live in `~/.hermes/scripts/`.
