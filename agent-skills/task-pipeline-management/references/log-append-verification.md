# File-Log Append Verification

Use this when a cron wrapper must add an audit record to `/home/successbrian/system_operations_log` after running `create_tasks.py`.

## Verified behavior

`create_tasks.py` writes its `log()` records to `ecosystem_central.system_operations_log`; it does not write the file log. The wrapper must capture the command result and add the file-level record itself.

## Safe sequence

1. Run the exact command and capture exit code, stdout, and stderr.
2. Read the complete current log before modifying it.
3. Inspect the final line. If it is concatenated or missing its terminating newline, replace only that final line with the same content plus a newline.
4. Append the new structured record.
5. Read the tail and assert that the new block is present and prior history remains intact.
6. Remove any temporary verifier script.

## Success block

```text
[ISO-UTC] Running: cd /home/successbrian && python3 scripts/financial/create_tasks.py
[ISO-UTC] Exit code: 0
[ISO-UTC] Output: (empty)
[ISO-UTC] Status: task_creation_cycle_success
```

## Failure block

```text
[ISO-UTC] Running: <exact command>
[ISO-UTC] Exit code: <non-zero>
[ISO-UTC] Output: <captured stdout/stderr>
[ISO-UTC] Status: task_creation_cycle_failure
```

After logging a failure, re-raise the exception or exit non-zero. Never report success merely because a wrapper wrote a success line.
