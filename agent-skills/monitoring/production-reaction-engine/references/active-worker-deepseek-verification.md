# Active-worker DeepSeek verification

Use this when a production reaction is DeepSeek-dependent but the balance helper reports `KEY_NOT_FOUND`, the service status is ambiguous, or an empty dry-run must be validated before suppressing delivery.

## Verification sequence

1. Run the reaction engine dry-run first. An empty result only means there are no unacknowledged alerts; continue with the acknowledged-but-unresolved DB gate.
2. Inspect the balance helper before trusting it. Confirm which profile `.env` it reads. A key or balance in one profile does not prove that the worker process has the key.
3. Identify the actual worker unit and its `EnvironmentFile`. Check both:
   - `systemctl cat <unit>` and `systemctl status <unit>`
   - the live process command line and `/proc/<pid>/environ`
4. Test key presence without printing the value. If the active unit's environment file or live worker environment lacks `DEEPSEEK_API_KEY`, treat that worker as hard-stopped even when another profile or a global `.env` has a valid key.
5. If a key is present in the worker's actual environment, call the balance/auth endpoint and record only status, availability, and redacted balance fields. Do not log the key.
6. Do not infer worker state from systemd alone: a unit can be inactive while a manually launched worker is still running, or a running process can be blocked by missing/invalid credentials.
7. Skip DeepSeek-dependent restarts when the active worker lacks a key or the live API reports a hard-stop state. A restart cannot repair missing credentials and can create restart churn.
8. After the gate, execute only a real mutation whose reaction is an auto-fix and whose live metric is still failing. Diagnostic checks such as revenue or email-pipeline inspection are not repairs.

## Cron decision

For an empty dry-run, collapse acknowledged unresolved alerts to one latest `(pipeline_name, metric_name)` pair, join the latest `production_hourly` bucket, check the six-hour outbox cooldown, verify the active worker/provider precondition, and apply root-cause dedup. If the only candidates are stale, recovered, cooldown-covered, diagnostic-only, or provider-hard-stopped, return `[SILENT]` rather than restarting or re-escalating.

## Evidence to retain

Record the unit name, whether the key is present in the unit/live process (never the key itself), service state, process elapsed time, API HTTP/auth result, latest metric bucket, and the final action/suppression reason. This makes a silent cron decision auditable without creating duplicate alerts.
