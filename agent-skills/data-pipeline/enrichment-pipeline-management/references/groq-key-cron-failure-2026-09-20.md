# Groq API Key Failure in Cron Context — Sep 20 2026

## What Happened
Ran `/home/successbrian/scripts/vera_news_intelligence.py` (the original Groq-based pipeline). The pipeline successfully:
1. Read 113 news items from `public.daily_brief_news` in `ecosystem_central` (91 stock_investing, 11 crypto, 7 AI, 3 bus_report, 1 open_source_ai)
2. Attempted entity extraction via Groq API — **FAILED with HTTP 401 (Invalid API Key)
3. Extracted 0 people, 0 companies
4. Logged "Report posted to altair.knowledge_bridge" (but the report was never actually persisted — the function swallows errors silently)

## Root Cause
The `_load_groq_key()` function checks these locations in order:
1. `os.environ.get("GROQ_API_KEY")` — empty in cron/runtime environment
2. `/home/successbrian/.hermes/.env` — either missing or has stale key
3. `/vibecoder/.env` — may not exist

**Critical gap**: It does NOT check `/home/successbrian/.hermes/profiles/altair/.env.bak` where a backup key exists (`GROQ_API_KEY=gsk_kH...xrGI` per AGENTS.md). A valid key exists but isn't in the loading chain.

## Failure Mode Signal
When the pipeline runs to completion (exit 0) but reports `0 people, 0 companies extracted`, check the Groq API key immediately. Log shows:
```
[vera-news] Extracted 0 people, 0 companies
[vera-news] Pipeline complete: 0 new people, 0 companies queued for enrichment
```
This is distinct from a script crash — the pipeline executes fully but produces zero entities.

## KB Schema Correction (manual inserts)
The pipeline's `post_knowledge_bridge()` inserts with columns `(sender, target, subject, body, urgency)` — WRONG for `llm_trainer` database.

Actual `llm_trainer.altair.knowledge_bridge` schema:
```
id, from_agent, to_agent, category, title, detail, actionable, status, created_at, read_at, actioned_at, urgency
```

Correct manual insert:
```sql
INSERT INTO altair.knowledge_bridge
  (from_agent, to_agent, category, title, detail, actionable, status, urgency, created_at)
VALUES
  ('vera_news_intelligence', 'altair', 'pipeline-report', 'Title here', 'Body here', false, 'unread', 'routine', NOW());
```

The pipeline connecting via `get_conn_eco()` to `ecosystem_central` also fails silently — `knowledge_bridge` table likely does not exist there; it lives in `llm_trainer`.

## Recommendations
1. Add `/home/successbrian/.hermes/profiles/altair/.env.bak` to the key search chain, or set `GROQ_API_KEY` directly in cron environment.
2. Fix `post_knowledge_bridge` column names and add error logging.
3. Use pattern-matching pipeline instead: `vera_news_intelligence_run.py` (the working version, no external API dependency).
4. Pre-flight check: `psql -h /var/run/postgresql -U successbrian -d ecosystem_central -t -A -c "SELECT count(*) FROM public.daily_brief_news WHERE created_at > NOW() - INTERVAL '26 hours';"`