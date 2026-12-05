# Runaway Polling Worker & Phantom Backlog (Aug 18 2026)

Class-level lesson from the 2.49M duplicate `qwen2.5_task` incident.

## The bug pattern

`results_bridge_daemon.py` (a daemon that turns `pipeline.searxng_results` rows into
`people.tasks` extraction tasks) re-processed the same rows every 30s for 4 weeks,
producing 2.49M duplicate tasks from only **34 distinct URLs**. Three simultaneous defects:

1. **No consumed-flag filter** — the SELECT lacked `AND processed = false`, so it re-read
   already-processed rows.
2. **Never marked rows consumed** — no `UPDATE ... SET processed = true` after bridging,
   so nothing ever advanced.
3. **`ORDER BY scraped_at ASC LIMIT 50`** — a permanent trap: since nothing was ever marked
   processed, the "50 oldest" never changed, so it re-bridged the same 50 rows forever.
   Math: 50 rows × 2 polls/min × 4 weeks ≈ 2.49M duplicates.

## The rule (any daemon that transforms a table)

1. Filter on the consumed flag in the SELECT: `AND processed = false`.
2. Mark rows consumed in the same cycle: `UPDATE ... SET processed = true`.
3. Backstop with a unique index on the dedupe key, e.g.
   `CREATE UNIQUE INDEX ... ON people.tasks (task_type, (prompt_data->>'url')) WHERE status='pending'`.
4. Add a `psycopg2.errors.UniqueViolation` handler that still marks the source row consumed,
   so a duplicate-URL insert marks processed instead of retry-looping every poll.

## Phantom-backlog diagnosis

A suspiciously large `pending` count is often a duplicating worker, not real work. Always
check distinct cardinality before sizing compute:

```sql
SELECT COUNT(*) AS total, COUNT(DISTINCT prompt_data->>'url') AS distinct_keys
FROM people.tasks WHERE task_type='qwen2.5_task' AND status='pending';
```

2.49M → 34 distinct = runaway duplication. If `distinct_keys` is 3+ orders of magnitude
below `total`, stop the worker and dedupe BEFORE adding compute, or you burn quota on garbage.
Keep one row per distinct key (the `MIN(id)` per key), delete the rest.

## Operational pitfalls hit while fixing it

- **`pkill -f <pattern>` matches your own shell.** If the pattern string appears in your own
  command line, pkill SIGTERMs the shell running it (exit -15). Kill by explicit PID:
  `ps -eo pid,args | grep <pattern> | grep -v grep | awk '{print $1}' | xargs kill`.
- **psycopg2 `%` escaping.** `LIKE 'searxng:%'` must be `LIKE 'searxng:%%'` (literal `%` → `%%`).
  `INTERVAL '%s hours'` does NOT bind — use `(%s * INTERVAL '1 hour')`. Symptom:
  `IndexError: tuple index out of range` at `cur.execute`.
- **`ollama stop <model>` won't unload if any process still holds a connection.** A live
  consumer (even idle) keeps the llama-server resident. Find holders via
  `sudo ss -tnp | grep 11434`, kill them, then unload. Killing the llama-server alone won't
  help if a systemd unit (e.g. `qwen-worker.service` in auto-restart) respawns the requester.
- **Local qwen2.5:7b consumers are several, not one.** As of Aug 2026: `qwen-worker.service`,
  `searxng-name-resolver.service`, `vera-worker.service`, `deep_research_loop.py`, and the
  original `qwen25_only_daemon.py`. Kill ALL of them (or repoint) or the model keeps reloading.
