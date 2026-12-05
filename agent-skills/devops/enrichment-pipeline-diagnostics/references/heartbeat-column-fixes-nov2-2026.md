# Heartbeat Column & Query Fixes — Nov 2 2026

## No `updated_at` in people.people
**Problem:** Every heartbeat query filtering `WHERE updated_at > now() - interval '24 hours'` fails:
`ERROR: column "updated_at" does not exist`

**Fix:** Use `created_date` for time-based filtering:
```sql
SELECT COUNT(*) FROM people.people WHERE created_date > now() - interval '24 hours';
```
This has broken heartbeat queries in 3+ consecutive sessions (Oct 29, Nov 1, Nov 2).

## Full aggregations timeout on people.people
**Problem:** Queries like `SELECT enrichment_state, COUNT(*) FROM people.people GROUP BY enrichment_state` timeout at 15-30s on the 290M+ row table.

**Fix:** 
- Use `BETWEEN` ID ranges for targeted queries: `SELECT COUNT(*) FROM people.people WHERE enrichment_state = 'none' AND id BETWEEN 1 AND 10000000`
- Use `SELECT reltuples::bigint FROM pg_class WHERE relname='people' AND relnamespace = 'people'::regnamespace` for fast row estimates
- Target specific WHERE clauses instead of full scans

## agent_dreams table uses `agent` not `agent_name`
**Schema:** `id, agent (varchar), category, training_topic, title, content, key_findings, metadata, created_at`

**Wrong:** `INSERT INTO public.agent_dreams (agent_name, ...)`
**Correct:** `INSERT INTO public.agent_dreams (agent, ...)`

## public.second_brain uses `created_at` not `confirmed_at`
**Schema:** `id, topic, category, content, confidence, source, verification, expires_at, tags, session_id, created_at, allm_pointer, allm_last_checked_at, allm_pointer_status`

**Wrong:** `ORDER BY confirmed_at DESC`
**Correct:** `ORDER BY created_at DESC`

## V4 Pro check is mandatory FIRST step
Before ANY enrichment work, query V4 Pro availability:
```sql
psql -h localhost -U successbrian -d ecosystem_central -t -A -c "SELECT available, usd FROM successbrian_os.v4pro_balance_history ORDER BY checked_at DESC LIMIT 1;"
```
If false or stale, skip enrichment or fall back to Ollama. Never assume V4 Pro is available.

## Running services ≠ producing data
All 27 enrichment services can be running with 0 new records in 24h:
- 14 verified-msv-scraper
- 12 wildcard-worker
- 2 searxng-worker
- searxng-name-resolver
- searxng-results-bridge
- vera_enricher
- enrichment-monolith
- gemini-enrichment

**Check data output, not just service status:**
- Latest `searxng_date` in people.people (stale = 77 days)
- Latest `msv_only` record age (stale = 7+ days)
- Latest enrichment state transitions
