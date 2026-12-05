# DealsDesk Operational Status Checks

Use this checklist when Brian asks how DealsDesk is going or when a health check needs a concise status report.

## Evidence pass

1. **Agent service**
   - `systemctl is-active dealsdesk-agent.service`
   - `systemctl is-enabled dealsdesk-agent.service`
   - `systemctl status dealsdesk-agent.service --no-pager -l`
   - Capture uptime, PID, recent cycle number, scanned count, and hit count.

2. **Daily runner**
   - Read the current date's runner log under `/home/dealsdesk/logs/`.
   - Classify each numbered stage as PASS, FAIL, or SKIP.
   - Search the log for `[ERROR]`, `FAILED`, traceback text, and the final completion marker.
   - Treat the final completion marker as process completion only; it does not override a failed stage.

3. **Database truth**
   - Query `ecosystem_central`, not a stale alternate database.
   - Verify table and column names with `information_schema` before writing status SQL.
   - Verify enum values before filtering on a status column.
   - Use `NOW() - INTERVAL '24 hours'` for a rolling 24-hour window.
   - Keep counts for ingestion/listings, grading queue, deal pipeline, alerts, and inventory separate.

4. **Report the actual state**
   - Say `healthy` only when the required agent and daily stages are healthy.
   - If the agent is active but grading failed, say exactly that: agent active, grading failed, inventory/other stages completed.
   - Include the failed stage's exact error and the last successful metrics.
   - Do not report a whole-system success from a zero-error-looking final line.

## Common interpretation pitfalls

- A service can be active and enabled while a child process or scheduled stage is failing.
- A log can end with `COMPLETE` even when an earlier stage returned an exception.
- A successful inventory audit does not prove the enhanced grader ran.
- Database row counts are useful only after checking the live schema; do not assume status values such as `new`, `pending`, or `failed` exist.
- Keep the 24/7 deal hunter and the daily runner as separate health signals.

## Reporting shape

Use one short status paragraph followed by the highest-signal facts:

- Agent: active/enabled, uptime, last cycle/hits
- Daily runner: stage failures or all stages passed
- Database: listing/grading/pipeline counts as available
- Inventory: available units, cost, stale count, estimated resale value when the audit completed

Do not dump raw SQL, full logs, or every table count unless Brian asks for the details.
