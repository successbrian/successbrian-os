# create_tasks.py — Post-Run Verification Protocol

## Context
Running `python3 scripts/financial/create_tasks.py` (the 8x/day SBOS orchestrator cron)
produces **no stdout** on success. Exit code 0 + empty stdout is the SUCCESS signal,
not a failure. This trips up agents that expect visible output.

## Two-Layer Logging
The script logs to **two independent systems**:

| Layer | Where | What it records |
|-------|-------|-----------------|
| **DB table** | `ecosystem_central.system_operations_log` | Per-action entries: `"Task creation cycle starting"`, `"Created task #N: ..."`, `"Task creation cycle complete: ..."` |
| **File log** | `/home/successbrian/system_operations_log` | Cron-wrapper-level summary: `[timestamp] financial/create_tasks.py \| exit=0 \| ...` |

**Both must be checked.** The DB log confirms internal execution; the file log confirms
cron-level success. A discrepancy (DB has entries but file doesn't) means the cron
wrapper didn't fire even though the script ran.

## Verification Steps (5-Check Protocol)

### 1. Check exit code + stdout
```bash
cd /home/successbrian && python3 scripts/financial/create_tasks.py 2>&1; echo "EXIT_CODE=$?"
```
- **Success:** `EXIT_CODE=0` with no error output
- **Failure:** `EXIT_CODE != 0` or traceback in stderr

> **PITFALL:** The `execute_code` tool flags `-c` flag scripts as `pending_approval`
> and auto-approves them. If you see `status: pending_approval` in the output, the
> command DID run — don't re-run it. Use the `terminal` tool instead for cleaner
> execution, or use `execute_code` with a script file rather than `-c` inline.

### 2. Check DB log entries
```sql
-- system_operations_log uses column "timestamp" NOT "created_at"
SELECT timestamp, subsystem, action_type, status, payload
FROM system_operations_log
WHERE subsystem = 'create_tasks'
ORDER BY timestamp DESC LIMIT 10;
```
- **Success:** final entry has `status = 'ok'` and message `"Task creation cycle complete: 0 projects created, 100 tasks created, 11 skipped"`
- **Failure:** entry has `status = 'error'` with error message in `payload`

> **PITFALL:** Column name is `timestamp`, not `created_at`. Querying `created_at`
> raises `column "created_at" does not exist`. The schema is:
> `id, timestamp, subsystem, action_type, status, payload, llm_response, error_message, execution_time_ms`

### 3. Check outbox report
```sql
SELECT created_at, source_agent, message_type, target_agent, subject, body
FROM successbrian_os.outbox
WHERE message_type = 'task_creation_report'
ORDER BY created_at DESC LIMIT 1;
```
- **Success:** latest report has `source_agent = 'create_tasks'`, `target_agent = 'altair'`,
  and body contains `Tasks created: 100` and `Tasks skipped: 11`
- The `body` column contains the full cycle summary (goals, projects, tasks, skips)

### 4. Check file log
```bash
tail -5 /home/successbrian/system_operations_log
```
- **Success:** last entry shows `[timestamp] financial/create_tasks.py \| exit=0 \| ...`
- Also check `logs/system_operations_log` — simpler format:
  `2026-09-04 19:19:03 [INFO] Task creation cycle executed successfully - exit code 0`

### 5. Check task table growth (sanity check)
```sql
-- tasks in the LIVE table (successbrian_os.tasks, NOT public.tasks)
SELECT created_at > NOW() - INTERVAL '10 minutes' AS recent,
       count(*) FILTER (WHERE status = 'backlog') AS backlog,
       count(*) FILTER (WHERE status = 'pending') AS pending,
       max(created_at) AS last_task
FROM successbrian_os.tasks;
```
- **Success:** `last_task` is within the last few minutes, `pending` or `backlog` grew
- **PITFALL:** Do NOT check `public.tasks` — that table is DEAD (no reader).
  Task IDs in the ~8000+ range confirm they went to `successbrian_os.tasks`.

## Expected Runtime Numbers (verify against live DB each run — do not hardcode)

The numbers below are **illustrative, not guaranteed**. The pipeline has grown substantially:
as of the 2026-09-17 run, the live DB showed **4,007 active goals** (vs ~1000+ when this
reference was first written), with the run creating the full 100-task cap while skipping
100 projects that already had open-task coverage and creating 0 orphan projects.

- Goals reviewed: 4,007+ active/planned goals (live DB count; has grown 4x since this
  reference was written)
- Tasks created: 100 (hard cap via `MAX_TASKS_PER_RUN`)
- Tasks skipped: 100 (projects that already have open task coverage) — was ~11 when this
  reference was written; the skip count is dynamic and must be read from the outbox report
- Projects created: 0 (when all goals already have projects)
- Run time: ~90 seconds (well under the 120s cron timeout)

**PITFALL:** Never hardcode expected counts in verification. The goal/project/task counts
grow every session, so the 5-check protocol must read the actual outbox report body and
task table state rather than compare against static numbers in this reference.

## Two-Layer Query Pitfall
When verifying via queries, **schema column names vary across tables**:

| Table | Timestamp column |
|-------|-----------------|
| `system_operations_log` | `timestamp` (not `created_at`) |
| `successbrian_os.outbox` | `created_at` |
| `successbrian_os.tasks` | `created_at` |
| `public.goals` / `public.projects` | `created_at` (goals) / `created_at` (projects) |

Always `\d <table>` or query `information_schema.columns` before composing queries.
