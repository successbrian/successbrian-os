# Runaway query triage (why the box is slow)

When a node is slow / Ollama generation times out / load average is 3x+ the thread count, check the DATABASE before blaming the model.

## Detect stuck queries
psql -U memory_writer -h localhost -d <db> -c "SELECT pid, application_name, client_addr, now()-query_start AS dur, left(query,160) AS q FROM pg_stat_activity WHERE state='active' AND query NOT ILIKE '%pg_stat_activity%' ORDER BY query_start;"

Signs of runaway:
- The SAME query in multiple concurrent copies (e.g. 6x "SELECT count(*) ... vera_candidates").
- Duration 5+ minutes for something that should be an index lookup (a count with DISTINCT doing a full scan of people.tasks).

## Kill stuck read-only queries
pg_terminate_backend is safe for SELECTs (no data loss). Do NOT kill writes without understanding them:
SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE state='active' AND now()-query_start > interval '5 minutes' AND query ILIKE '%people.tasks%' AND query NOT ILIKE '%INSERT%' AND query NOT ILIKE '%UPDATE%' AND query NOT ILIKE '%DELETE%' AND pid <> pg_backend_pid();

## Root cause (fix, don't just re-kill)
1. Missing index — a DISTINCT count over people.tasks (task_type, status) full-scans. Add: CREATE INDEX CONCURRENTLY ... ON people.tasks (task_type, status);
2. Runaway cron/script firing the same expensive query repeatedly and stacking copies. Find it: crontab -l (all users), grep -rn "<query phrase>" across the filesystem and other Hermes profiles (~/.hermes/profiles/*/scripts and */cron). Throttle it or point it at the new index.

## Real example (Sep 2026)
K11 load 50 on 16 threads; a 2B model couldn't generate 150 tokens in 5 min. Cause: 6x stuck "vera_candidates" DISTINCT full-scans on people.tasks (55 min each) plus "WITH claimed AS" task-claim queries. The fix is killing the stuck SELECTs + adding the missing index + throttling the monitoring cron — NOT the model. A slow model on a loaded box is a DB problem, not a model problem.
