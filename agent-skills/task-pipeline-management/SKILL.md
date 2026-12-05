---
name: task-pipeline-management
title: Task Pipeline Management
description: Manage SuccessBrianOS task creation cycle.
version: 1.1.0
author: Brian
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Task Pipeline Management

Manages the SuccessBrianOS task creation cycle that keeps the project pipeline full by generating tasks from goals and projects in the delegation system.

## When to Use
Run when you need to ensure the project pipeline has sufficient tasks for worker agents to process. This is typically executed every 4 hours via cron to maintain a steady flow of work.

## Why This Matters
The task creation engine is the heartbeat of the SuccessBrianOS ecosystem. Without a steady stream of prioritized tasks, worker agents idle, opportunities are missed, and the system stagnates. This skill ensures the pipeline remains full and properly prioritized.

## How It Works
The `create_tasks.py` script:
1. Reads active goals and projects from the `ecosystem_central` database
2. Uses LLM (or heuristic fallback) to generate task descriptions and priorities
3. Creates and assigns tasks to appropriate worker agents
4. Respects runtime limits (max 100 tasks per run, max 50 projects per run)
5. Logs results to both file and database for monitoring

## Step-by-Step Execution

### 1. Environment Preparation
```bash
cd /home/successbrian
source /home/successbrian/.hermes/hermes-agent/venv/bin/activate
```

### 2. Run the Task Creation Cycle
```bash
python3 scripts/financial/create_tasks.py
```

### 3. Verify Execution
Run the exact command requested and capture its exit code plus stdout/stderr. Empty stdout is not a failure when the process exits 0.

**Important logging reality (verified Sep 2026):** `create_tasks.py` writes its `log()` records to the `ecosystem_central.system_operations_log` database table only. It does not write `/home/successbrian/system_operations_log`. If the cron request requires the file log, the cron wrapper must record the run there after capturing the result.

### Verified schema-alignment fix (Sep 2026)

The script reads goals/projects from `public` but originally queried unqualified `tasks` for coverage while inserting into `successbrian_os.tasks`. Because the connection search path resolves unqualified `tasks` to `public.tasks`, every run saw no coverage in the active queue and created duplicate tasks. The insert also ignored `project_id`.

The corrected pattern is:

- Read open coverage from `successbrian_os.tasks` using `project_id` and active statuses.
- Insert new tasks into `successbrian_os.tasks` with both `goal_id` and `project_id`.
- Verify the live schemas and search path before changing or trusting unqualified table names.

After this fix, a real cycle created 100 new tasks with `project_id` populated and skipped 116 already-covered projects. Do not run the old unqualified-query version again; it will keep generating duplicates.

On success, append a structured block such as:
```text
[ISO-UTC] Running: cd /home/successbrian && python3 scripts/financial/create_tasks.py
[ISO-UTC] Exit code: 0
[ISO-UTC] Output: (empty)
[ISO-UTC] Status: task_creation_cycle_success
```

On failure, append the command, non-zero exit code, and the captured error, then re-raise or exit non-zero. Verify both destinations separately: the database log confirms the script's internal record, while the file log confirms the cron-level audit trail.

**Log-path disambiguation:** When a cron request says to log to `system_operations_log` without another path, write the cron-level record to `/home/successbrian/system_operations_log`. Do not silently choose `/home/successbrian/logs/system_operations_log` or `/home/successbrian/logs/system_operations_log.log`; those are separate artifacts. Confirm the requested destination before logging.

Before appending to the accumulating file log, inspect its tail. If the final line is malformed or concatenated without a newline, repair only that final line first; preserve all prior content, then append the new record and verify the tail again. See `references/log-append-verification.md` for the safe pattern.

When using a targeted patch tool to append, never match only a repeated timestamp/status line. Include enough unique surrounding context (for example, the preceding `Running`/`Exit code`/`Output` lines or the complete previous block) so exactly one location matches. If the patch tool reports multiple matches, stop and reread the tail; do not use `replace_all`. Fallback: `terminal` with `echo "..." >> /path/to/log`. Example: `references/session-2026-09-19-task-creation-cycle.md`. After the patch, read the tail and verify that the previous block is unchanged and the new block is the final record.

### 4. Verify File-Log Changes

When a cron wrapper modifies an accumulating audit log, run the reusable verifier:

```bash
python3 /home/successbrian/.hermes/profiles/altair/skills/task-pipeline-management/scripts/verify_audit_log_append.py \
  --log /home/successbrian/system_operations_log \
  --previous-lines-json '["..."]' \
  --final-lines-json '["..."]'
```

Pass the exact preceding block and exact new block as JSON string arrays. The verifier asserts that the preceding block is unchanged, the new block is the final content, and the file ends with a newline. It reports only this focused append invariant; it is not evidence that a canonical test suite is green.

If the verifier is unavailable, use the temporary-script pattern below as a fallback. Create it with an OS-safe path such as `tempfile.mkstemp(prefix='hermes-verify-', suffix='.py', dir='/tmp')`, assert the exact final block, assert the preceding block is unchanged, assert the file ends with a newline, and remove the verifier in a `finally` block. Treat this as an ad-hoc verification, not as evidence that a canonical test suite is green.

Example assertion target:

```python
assert lines[-4:] == expected_final_block
assert lines[-8:-4] == expected_previous_block
assert text.endswith('\n')
```

Keep the verifier focused on the changed behavior and clean it up even when an assertion fails. This catches accidental truncation, malformed appends, and prior-history damage without turning a one-off audit-log change into a permanent test artifact.

### 5. Expected Output Indicators
- Exit code 0 indicates successful execution
- Database entries show the script's start, progress, and completion records
- When file logging is required, the file shows the cron command, exit code, output, and status
- Task count output is reasonable (0-100 tasks typically)
- No error messages in stderr output

## Worker Capability Audit (Sep 20, 2026)

**Critical finding:** SBOS workers are **monitoring/maintenance loops**, not improvement workers. They check things, log that they checked, and move on. They do NOT write code, fix bugs, deploy, or push commits.

**Evidence (verified Sep 20):**
- 2,315 completed tasks with notes in 24h — workers ARE logging activity
- 0 tasks mentioning fix/deploy/commit/migration — workers are NOT writing code
- Git shows 0 commits in 24h on either repo
- System operations log contains vendor discovery scans, arbitrage runs, and an unresolved purchase-workflow type mismatch

**What they do:**
- Service health checks (loop every 30s)
- Vendor discovery pipeline scans (cron)
- Arbitrage detection runs (currently finding no opportunities)
- Research and monitoring tasks

**What they don't do:**
- Write code
- Fix bugs
- Deploy anything
- Push commits
- Improve the OS

**Implication:** Launch goals requiring builder work (code, deploy, configure) will NOT be picked up by current workers. They need either a dedicated builder worker (different capability class) or manual execution by Altair or another capable agent.

**Verification method:** Query `successbrian_os.tasks` for completed tasks mentioning `fix`, `deploy`, `commit`, or `migration`. If the count is 0, treat the workers as monitoring-only. Do not claim that a task-routing fix means autonomous improvement is occurring; verify actual execution and artifact changes separately.

## Worker Capability Audit (Sep 20, 2026)

**Critical finding:** SBOS workers are **monitoring/maintenance loops**, not improvement workers. They check things, log that they checked, and move on. They do NOT write code, fix bugs, deploy, or push commits.

**Evidence (verified Sep 20):**
- 2,315 completed tasks with notes in 24h — workers ARE logging activity
- 0 tasks mentioning fix/deploy/commit/migration — workers are NOT writing code
- Git shows 0 commits in 24h on either repo
- System operations log contains vendor discovery scans, arbitrage runs, and an unresolved purchase-workflow type mismatch

**What they do:**
- Service health checks (loop every 30s)
- Vendor discovery pipeline scans (cron)
- Arbitrage detection runs (currently finding no opportunities)
- Research and monitoring tasks

**What they don't do:**
- Write code
- Fix bugs
- Deploy anything
- Push commits
- Improve the OS

**Implication:** Launch goals (#2148-#2157) requiring builder work (code, deploy, configure) will NOT be picked up by current workers. They need either a dedicated builder worker (different capability class) or manual execution by Altair or another capable agent.

**Verification method:** Query `successbrian_os.tasks` for completed tasks mentioning `fix`, `deploy`, `commit`, or `migration`. If the count is 0, treat the workers as monitoring-only. Do not claim that a task-routing fix means autonomous improvement is occurring; verify actual execution and artifact changes separately.

## Response Discipline

After any investigation or tool run, always return a concise user-facing result. Never end a turn with an empty response after making tool calls. State:
1. what was verified;
2. what is still blocked or unproven; and
3. the next action, if one is needed.

## Key Configuration Details

### Script Location
- `/home/successbrian/scripts/financial/create_tasks.py`

### Logging Destinations
- File: `/home/successbrian/system_operations_log`
- Database: `ecosystem_central.system_operations_log` table

### Runtime Limits (Hardcoded in Script)
- `MAX_TASKS_PER_RUN = 100` (keeps run time under 2 minutes)
- `MAX_PROJECTS_PER_RUN = 50` (caps orphan project creation)

### LLM Configuration
The script uses Sonic for LLM-powered task generation but falls back to heuristics when:
- Sonic (local llama-server) is unreachable or overloaded

(DeepSeek cloud removed 2026-12-05 — there is no DEEPSEEK_API_KEY anymore; Sonic is the base model.)

## Verification Checklist\nAfter running, confirm:\n1. [ ] Script executed with exit code 0\n2. [ ] File log shows successful completion timestamp with exit=0\n3. [ ] Database shows new entries in `system_operations_log`\n4. [ ] Task count output is reasonable (0-100 tasks typically)\n5. [ ] No error messages in stderr output\n\n## Session References\nChronological record of task creation cycle executions:\n- `references/session-2026-09-07-task-creation-execution.md` — First documented run; null byte workaround discovered\n- `references/session-2026-09-08-task-execution-gap.md` — Creation works but execution layer gap found\n- `references/session-2026-09-18-task-creation-cycle.md` — Clean run, documented pattern confirmed end-to-end
- `references/session-2026-09-19-task-creation-cycle.md` — Clean run; patch-on-repeated-line failure documented; second_brain/knowledge_bridge schema reference
- `references/session-2026-09-20-task-creation-cycle.md` — Clean run; patch with full-block context succeeded; log path disambiguation (3 candidates) documented

## Troubleshooting

### Common Issues
- **Python/venv problems**: Ensure you're using the correct venv Python (`/home/successbrian/.hermes/hermes-agent/venv/bin/python3`)
- **Database connection fails**: Verify `ecosystem_central` database is accessible and credentials in script are correct
- **Script not found**: Confirm path `/home/successbrian/scripts/financial/create_tasks.py` exists and is executable

### If LLM is Disabled (Heuristic Fallback)
The script will print: "LLM disabled — using heuristic fallback (Sonic unavailable)"
This is normal when the local Sonic endpoint is not reachable. Tasks will still be created using rule-based heuristics.

## Integration Points
This skill interacts with:
- **Delegation System**: Reads from `goals` and `projects` tables
- **Worker Agents**: Created tasks are assigned to appropriate agents (e.g., oliabo-lead, vera, etc.)
- **Monitoring System**: Outputs feed into ecosystem health checks
- **Cron System**: Typically triggered by `/cron/financial/task-creation` or similar

## Best Practices
1. **Run Regularly**: The cron job should execute every 4 hours to maintain pipeline flow
2. **Monitor Output**: Always verify both exit code and log entries
3. **Check Skipped Tasks**: Non-zero "skipped" count may indicate filtering or constraints
4. **Review Task Quality**: Periodically inspect created tasks for relevance and clarity
5. **Maintain Venv**: Keep `/home/successbrian/.hermes/hermes-agent/venv/` updated and functional\n6. **Quick Verification**: For fast validation, check that the last line of `/home/successbrian/system_operations_log` contains \"exit=0\" and \"Task creation cycle completed successfully\"

### ⚠ Tool selection for appending — NEVER use `write_file`

`write_file` **always overwrites the entire file**, even if the new content is shorter. On 2026-09-17, using `write_file` to append a log entry reduced `/home/successbrian/system_operations_log` from 74 lines to 4 lines in a single call, destroying ~3 weeks of cumulative run history. The PostgreSQL DB table was unaffected.

**Rule:** For any accumulating log file, NEVER use `write_file`. Use one of these instead:
- `patch` — match the last block and add the new block after it (old_string → old_string + new_block)
- `terminal` with `echo "..." >> /path/to/log` or `cat >> /path/to/log`

After appending, verify integrity: previous lines unchanged, new entry is last, file ends with newline. Run `python3 scripts/verify_audit_log_append.py` (see `references/log-append-verification.md`) or use the ad-hoc tempfile pattern from the same reference. For a real-world case study of what happens when this rule is violated, see `references/writefile-truncation-incident.md`.

## Troubleshooting

## Related Skills
- `opportunity_scan`: For 4x daily revenue/scanning cycles that may feed goals
- `deal-sourcing-cycle`: For deal sourcing that creates projects feeding into this pipeline
- `vp-generic-strategies`: For broader VP-level strategic patterns this skill implements