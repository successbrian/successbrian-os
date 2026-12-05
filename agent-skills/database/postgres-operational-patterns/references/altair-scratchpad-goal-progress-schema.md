# Altair scratchpad / learnings / goal-progress schema

Reusable schema notes for scripts that summarize or advance ecosystem work
(shift reports, daily briefs, goal-progress workers). Verified live 2026-09-15.

## Connection (TCP auth via ~/.pgpass)
Host `100.118.53.47`, db `ecosystem_central`, user `successbrian`. Password lives in
`~/.pgpass` as `100.118.53.47:5432:ecosystem_central:successbrian:<pw>`.
To connect deterministically in Python, read `~/.pgpass`, split each line on `:`, and
match the first four fields `host:port:db:user` (the password may itself contain `:`,
so join `parts[4:]`). Or just `psycopg2.connect(host="100.118.53.47", dbname=..., user="successbrian")`
and let libpq resolve pgpass. Do NOT hardcode the password in committed scripts.

## altair.scratchpad
Columns: id, content (text), category (text), status ('new' default), created_at,
processed_at, note (jsonb).
Categories observed: `goal_progression`, `shift-start`, `shift-report`, `strategy`,
`operations`, `governance`, `idea`, `intel`, `discovery-workflow-goals`.

## goal_progression rows — the progress ledger
Category `goal_progression`. `content` is a human summary; `note` jsonb carries the
machine-readable record:
```json
{"goal_id": 1458, "title": "Activate DealsDesk Deal Pipeline", "priority": "high",
 "basis": "tasks", "old_progress_pct": 0, "new_progress_pct": 95,
 "details": [{"note": "...", "done_tasks": 2, "reflected_pct": 95, "all_tasks_done": true}],
 "worker": "goal_progression", "ts_utc": "..."}
```
To compute "top movers since X": `SELECT note FROM scratchpad WHERE category='goal_progression' AND created_at >= X`,
group by `goal_id`, delta = latest `new_progress_pct` - earliest `old_progress_pct`.
Also present: `goal_progression correction: goal N 40% -> 0%` rows (partial-not-all-done)
with the same note shape — they lower progress, so min/max per goal handles both.
NOTE: the `note` jsonb may arrive as a Python dict OR a JSON string depending on psycopg2
config — normalize with a helper (`isinstance(x, dict) and x or json.loads(x)`) before `.get()`.

## altair.brian_learnings
Columns: id, content, source, importance ('normal'|'high'|'critical'), status
('unshared'|'shared'|'acknowledged'), created_at, shared_at, acknowledged_at.
"Unshared insights to surface to Brian" = `WHERE status='unshared'`.
Order by `CASE importance WHEN 'critical' THEN 0 WHEN 'high' THEN 1 ELSE 2 END, created_at DESC`.

## public.goals
Active queue = `status='active'` (also completed/cancelled/blocked). priority
low/medium/high/critical. `progress_pct` is integer. Many 'active' goals sit at
`progress_pct=100` (work done, never formally closed) — do NOT auto-close them
(autonomy boundary); surface for Brian's explicit call.
