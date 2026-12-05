# Production Reaction Engine — Verification Patterns

Use these patterns when running or auditing `production_reactions.py` or any metric-triggered auto-reaction.

## 1. Never Trust Metric Cache — Query Source Tables

The reaction engine may report stale metrics (e.g. "Leads created in last hour: 198" when DB shows 0). **Always verify against the live source table** before escalating.

```sql
-- Oliabo leads last hour
SELECT count(*), max(created_at) FROM lead_scraper.oliabo_leads WHERE created_at > NOW() - INTERVAL '1 hour';

-- If DB returns 0 but engine reported >0 → FALSE ALERT
```

## 2. Task Throughput: Use `completed_at`, NOT `created_at`

`people.tasks.created_at` is creation time, not completion time. Measuring throughput with `created_at` gives false negatives (tasks created hours ago but completing now).

```sql
-- Correct
SELECT count(*) FROM people.tasks WHERE task_type='msv_lookup' AND completed_at > NOW() - INTERVAL '1 hour';

-- Wrong
SELECT count(*) FROM people.tasks WHERE task_type='msv_lookup' AND created_at > NOW() - INTERVAL '1 hour';
```

## 3. `people.tasks` Schema Caveats

This table has **no `updated_at` column**. Columns: `id, person_id, task_type, event_date, due_date, status, priority, assigned_to, notes, created_at, completed_at, source_group, prompt_data, result_data, model_name, processing_time, worker_id`.

- Do NOT query `updated_at` — queries will fail.
- For "last activity" use `completed_at` (terminal statuses) or `created_at` (pending queue depth).

## 4. vera_enricher Crash Detection

vera_enricher.py is launched by cron cycles, not systemd. It may appear alive (PID exists) but be stuck or dead.

- Check log freshness: `stat /tmp/vera_enricher.log` — if mtime > 2h old, the process is likely crashed or stuck.
- Check actual task completions:
  ```sql
  SELECT count(*) FROM people.tasks WHERE task_type='vera_enrich' AND completed_at > NOW() - INTERVAL '1 hour';
  ```
- If log is stale AND task completions = 0 → escalate as vera_enricher DOWN, not just slow.

## 5. Revenue Pipeline Multi-Source Verification

`revenue.revenue_hour` and `velocity_events` may be empty even when deal pipeline has stale activity. Verify all three:

- `dealsdesk.deal_pipeline` (stage counts, `updated_at`)
- `public.velocity_events` (event volume)
- `dealsdesk.stream_revenue` or `dealsdesk.cashflow` (actual cash)

## 6. MSV Worker Status ≠ Throughput

20+ `msv-scraper-*` processes running does NOT mean throughput is healthy. Workers may be alive but rate-limited (Cloudflare 429/403) or stuck on slow sites. Always pair process count with terminal-task throughput (`done` + `failed` per hour).

## 7. Oliabo Scraper Source Validation

When `oliabo_leads` creation stops, check `source` distribution:

```sql
SELECT source, count(*), max(created_at) FROM lead_scraper.oliabo_leads GROUP BY source ORDER BY 2 DESC LIMIT 20;
```

If one source accounts for >80% of leads and it stops, the entire pipeline dies. Identify and restart the specific scraper, not just "check scrapers generically".

## 8. DB Credentials & Access

- `people_unified` local: `memory_writer` / `Mem0ry_Wr1t3!2026` on `127.0.0.1`
- `lead_scraper` local: same
- `ecosystem_central` local: same
- Remote (100.118.53.47): `successbrian` / `Succe55Brian!2026`

Use `psql -h 127.0.0.1 -U memory_writer -d <db>` for local verification.

## 9. Reaction Script Credential Consistency

`get_people_unified_conn()` and similar helpers in SBOS reaction scripts **must not hardcode** `memory_writer` / `Mem0ry_Wr1t3!2026`. That credential works only on `127.0.0.1`. When the script runs against the remote host (`100.118.53.47`), authentication fails.

**Fix pattern:** reuse the same env-var pair as the primary connection:
```python
# Bad
return psycopg2.connect(host=HOST, dbname="people_unified", user="memory_writer", password="Mem0ry_Wr1t3!2026")

# Good
return psycopg2.connect(host=HOST, dbname="people_unified", user=ECOSYSTEM_USER, password=ECOSYSTEM_PASS)
```

## 10. `production_alerts` Write Permissions

The `successbrian` role has **SELECT-only** on `public.production_alerts`. UPDATE/acknowledge calls raise `InsufficientPrivilege` and abort the reaction loop if uncaught.

**Fix pattern:** wrap acknowledge/resolve in try/except so a permission gap does not kill the entire run.
```python
try:
    cur.execute("UPDATE production_alerts SET acknowledged=true WHERE id=%s", (aid,))
except Exception as e:
    print(f"Could not mark alert {aid} acknowledged: {e}")
```

## 11. Connection Pool Exhaustion from Per-Alert Connections

The SBOS Postgres cluster allows 200 connections (`superuser_reserved_connections=3`). Reaction scripts that open a fresh connection for every alert cycle can exhaust the pool when the `successbrian` user already has 180+ idle connections from fleet workers.

**Mitigations:**
- Reuse a single connection for the entire `run_reactions()` pass.
- Pre-run idle-connection cleanup: terminate `successbrian` backends idle >30s via `pg_terminate_backend` if pool is near limit.
- Never leave `psql` subprocesses or long-running tool calls holding idle connections across reaction batches.

## 12. systemd Restart: `--user` vs System-Level Units

`systemctl --user restart <service>` fails for **system-level** units (e.g. `vera_enricher.service`, `msv-scraper@*.service`). These are owned by root/systemd, not the user session.

**Fix pattern:**
```bash
# Wrong
systemctl --user restart vera_enricher.service

# Right
sudo systemctl restart vera_enricher.service
# fallback: kill old PID + spawn fresh process
```

## 13. Playwright Service Stop Timeouts

Services running Playwright/Chromium (e.g. `msv-scraper@*.service`) often fail to stop cleanly within the default `TimeoutStopSec=30`. systemd logs show:
```
State 'stop-sigterm' timed out. Killing.
Failed to kill control group ... Invalid argument
```
This produces restart-counter churn without actually cleaning up the browser process.

**Fix pattern:** increase `TimeoutStopSec` to 180–210s in the systemd unit, or set `KillMode=mixed` + `TimeoutStopSec=180`. If the unit already uses `KillMode=process` (Altair pattern), 30s is usually too short for Playwright teardown; bump to 90s minimum.
