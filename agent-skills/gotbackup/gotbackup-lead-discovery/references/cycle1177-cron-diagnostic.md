# Cycle #1177 Cron Diagnostic Pattern

## The Problem
Cycle #1177 returned 0/0 across ALL sources despite 5,188 viable records in the DB.
Root cause: `SQL_FREE_EMAIL_FILTER = ''` (empty string) in the cron-executed script.

## Diagnostic Pattern — ALWAYS CHECK CRON FIRST

When a cycle returns 0/0, the diagnostic sequence is:

1. **Check cron job config** (`jobs.json`) — the `prompt` field determines what actually executes, NOT the workdir.
2. **Compare cron prompt script vs. workdir script** — they often differ.
3. **Check `SQL_FREE_EMAIL_FILTER` in BOTH locations** — the workspace version and the gotbackup-agent-output version can have different values.
4. **Check ALL copies** — when 3+ copies exist (workspace root, workspace/scripts, gotbackup-agent-output), each can have different filter values.

## Cycle #1177 Evidence
- **Cron prompt**: `python3 /home/agents/workspace/cycle1177_find_apply.py` (workspace root)
- **Workdir**: `/home/successbrian/gotbackup-agent-output` (suggested gotbackup-agent-output version)
- **Workspace script filter**: `SQL_FREE_EMAIL_FILTER = ''` (EMPTY — BROKEN)
- **Gotbackup script filter**: `SQL_FREE_EMAIL_FILTER = (production regex)` (CORRECT)
- **Workspace/scripts copy**: `SQL_FREE_EMAIL_FILTER = (production regex)` (CORRECT)

Cron executed the BROKEN workspace version, not the CORRECT gotbackup version.

## Rule
**NEVER assume cron executes from workdir.** Always verify the cron prompt field points to the same script path you're inspecting. The cron prompt is the source of truth for what actually runs.
