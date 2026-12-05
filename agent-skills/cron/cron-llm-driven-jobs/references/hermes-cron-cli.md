# hermes cron CLI — the real registration mechanism

There is NO `cronjob` tool available to subagents. Even when a task brief says "register
cron jobs via the cronjob tool (action='create')", the actual mechanism is the `hermes cron`
CLI. Verified 2026-09-15 (Hermes v0.20.0).

## Register a job

```bash
# LLM-driven job — prompt injected into a fresh agent session each run
hermes cron create "0 8 * * *" --name "job-name" --skill my-skill --deliver local \
  "Self-contained task prompt..."

# no-agent script watchdog — script stdout delivered verbatim, no LLM
hermes cron create "30 5 * * 1,2" --name "crew2-shift-kickoff" \
  --script crew2_shift_kickoff.py --no-agent --deliver local
```

`hermes cron create --help` shows full flags. Key ones:
- `--name NAME` — human-friendly job name.
- `--deliver DELIVER` — origin | local | telegram | discord | signal | platform:chat_id.
- `--skill SKILLS` — attach a skill (repeatable).
- `--script SCRIPT` — path under `~/.hermes/scripts/`.
- `--no-agent` — skip the LLM; run `--script` and deliver its stdout verbatim.
- `--workdir DIR` — absolute cwd + injects AGENTS.md/CLAUDE.md/.cursorrules from that dir.
- `--model` / `--provider` — pin the job to a specific inference model/provider.
- `--repeat N` — optional repeat count.

## no-agent script jobs — requirements
- The script filename MUST live in `~/.hermes/scripts/` (NOT `~/scripts/`). The scheduler
  resolves the `--script` name relative to that dir. Copy + `chmod +x` before creating.
- `.sh`/`.bash` run via bash; everything else via Python.
- Empty stdout = silent (watchdog pattern: print only on failure).
- Script must be self-contained (no prompts, no stdin, handles its own errors). For a
  "write a summary row + print it" job, do the DB write AND `print()` in the same script so
  the note lands in the DB and stdout lands in the delivery target.

## Verify / manage
- `hermes cron list` — shows Name, Schedule, Next run, Deliver, Script, Mode, Last run.
- `hermes cron run <id>` — force-run on next scheduler tick.
- `hermes cron status` — is the scheduler running?
- `hermes cron runs <id>` (alias `history`) — durable execution attempts.
- `hermes cron remove <id>` (alias `rm`/`delete`); `pause` / `resume` / `edit` / `tick`.

## Worked example — "Crew 2 shift" (Mon/Tue autonomous workday)
Kickoff `30 5 * * 1,2` (script writes `shift-start` note), report `0 16 * * 1,2`
(script writes `shift-report` note + prints it). Both `--no-agent --deliver local`.
Scripts: `crew2_shift_kickoff.py` + `crew2_shift.py` (in `~/scripts/`, mirrored to
`~/.hermes/scripts/`). Report reads `goal_progression`/`brian_learnings`/`scratchpad`
deltas since the last `shift-start` note (see
`postgres-operational-patterns` → `references/altair-scratchpad-goal-progress-schema.md`).
