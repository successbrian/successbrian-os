# Cron Mode Process Handling & knowledge_bridge Schema — Sep 16, 2026

## Background Process Handling in Cron Mode

- **`notify_on_complete` and `watch_patterns` are NOT available in cron sessions.** The system explicitly warns: "notify_on_complete / watch_patterns are not available in this session — it cannot receive an async completion after the turn ends (a one-shot runner such as `hermes -z`, a cron job, a Kanban worker, or a stateless HTTP endpoint)."
- **Use `process.poll()` with explicit timeout** to monitor background tasks. Long-running HN extraction scripts may produce NO output for extended periods (this session: 43 seconds with empty output before completion).
- **Do not rely on `notify_on_complete`** for cron jobs — it silently fails. Always use polling pattern.

## knowledge_bridge INSERT Schema (Exact)

```sql
-- knowledge_bridge has 9 columns (id is serial/auto):
-- agent_name, intel_type, severity, title, summary, full_report, source_urls, raw_data, processed_at
INSERT INTO public.knowledge_bridge
  (agent_name, intel_type, severity, title, summary, full_report, source_urls, raw_data, processed_at)
VALUES
  ('altair', 'credit-scout', 'info', 'title', 'summary', 'full', ARRAY['url1','url2'], '{}', NOW());
```
- `source_urls` is `text[]` — use `ARRAY['url1','url2']::text[]`
- `raw_data` is `jsonb` — use `'{}'` for empty
- Count columns carefully: providing 8 values for 9 columns (id is auto) causes "INSERT has more target columns than expressions"

## Session Result

- 6 new prospects inserted and verified via HN Firebase about-field extraction
- Database totals after session: 9,568 credit-scout people, 9,370 credit-scout emails
- Second brain write-back completed via knowledge_bridge entry
