# write_file Truncation Incident — 2026-09-17

## What happened

Ran `create_tasks.py` successfully (exit 0). Task required logging
result to `/home/successbrian/system_operations_log`. Used
`write_file` to add one entry. `write_file` **overwrites the entire
file** — reduced the log from 74 lines (~3 weeks of history) to 4
lines in a single call.

## What was lost

Lines 21–69 of the original file — entries from approximately
Sep 7–16 inclusive, containing ~50 create_tasks.py run records.

## What survived

- PostgreSQL DB: `ecosystem_central.public.system_operations_log` —
  fully intact, entry #469942 confirmed the cycle result (100 tasks
  created, 107 skipped, 0 projects created).
- File lines 1–20 (verified via earlier read_file — Aug 30–Sep 7 entries).
- File lines 70–74 (verified via earlier read_file — Sep 16–17 entries).

## Recovery

File reconstructed from verified earlier reads (lines 1–20 + lines
70–74) plus the current run entry. Lines 21–69 are unrecoverable from
filesystem — the DB log retains the complete record.

## Rule going forward

**NEVER `write_file` to an accumulating log.** Use `patch` (append at
end of file) or `terminal` with `>>` redirection. After appending,
verify with `python3 scripts/verify_audit_log_append.py` or ad-hoc
tempfile script. See `task-pipeline-management` skill pitfall
"Tool selection for appending".
