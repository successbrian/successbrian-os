# Legacy run_all_deliberation.py Silent No-Op Trap

## Context
Discovered while running the Saturday deliberation cycle script.
The script at `/home/agents/workspace/scripts/run_all_deliberation.py` is a
**legacy** deliberation script that uses the broken subprocess CLI pattern
(`hermes --profile <profile> --provider deepseek -m deepseek-chat -z <prompt>`).

## What Happens
1. Script reads `tasks.json` at `/home/successbrian/deliberations/tasks.json`
2. Filters for `status == "pending"` tasks
3. Asks local agents (altair, lyra, oliabo-lead, real-estate-lead) via subprocess CLI
4. Writes updated `tasks.json`, then bridges pending tasks to `for_gamma.json`

## The Silent No-Op Trap
All 26 tasks in `tasks.json` were already processed by the in-process
`saturday_deliberation.py` runner on August 28 (status = `altair_reviewed`,
`reviewed`, or `decided`). **Zero** tasks have `status == "pending"`.

Script output:
```
=== SATURDAY DELIBERATION RUN ===
[22:49] Processing 0 tasks...

Done. 0 tasks processed locally.
```

**Exit code 0** — false success. No deliberation occurred, no opinions collected,
`for_gamma.json` NOT updated (still stale from July 18).

## Why It's Broken Even With Pending Tasks
Subprocess CLI path with `--provider deepseek` produces complete provider chain
failure — all agents return `"ERROR: No output from provider"`. The July 18
`for_gamma.json` artifacts confirm: every entry shows `"ERROR: No output from provider"`.

## for_gamma.json Staleness
In-process runner handles Gamma bridging via `output_delivery.py` (PostgreSQL
+ Telegram + AnythingLLM), NOT via this script's `send_to_gamma()`. So
`for_gamma.json` is a stale legacy artifact when only the in-process path runs.

## Red Flags
- Script exits 0 with "0 tasks processed" — operator may think deliberation is healthy
- `for_gamma.json` mtime >> script run time — Gamma not bridged
- All agent opinions show "ERROR: No output from provider" — subprocess path broken

## Correct Approach
Use the in-process runner instead:
```
python3 /home/successbrian/.hermes/profiles/altair/skills/saturday-deliberation/saturday_deliberation.py
```
This uses `delegate_task` for parallel execution within the main Hermes session,
which has full agent knowledge and working provider fallback chains.