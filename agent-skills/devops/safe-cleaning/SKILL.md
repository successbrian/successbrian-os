---
name: safe-cleaning
description: "Use when cleaning files or skills. Read, verify, quarantine."
version: 1.0.0
author: Altair
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [cleaning, safety, quarantine, deletion, read-before-delete, verify, cleanup, dry-run]
    related_skills: [destructive-change-safety, safe-data-purge, second-brain]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Safe Cleaning (Extremely Safe)

**Trigger:** Use for ANY cleanup task — deleting or batch-modifying files,
skills, stale data, logs, configs, DB objects, or services. If you are about
to remove, delete, purge, or change more than one thing, run this procedure.

**Prime directive:** READ before delete. VERIFY before delete. QUARANTINE
(never hard-delete). ONE at a time. VERIFY after.

## The 8 Gates

Run every candidate through all 8 gates, in order. If any gate fails or is
uncertain, STOP and ask Brian before proceeding.

### Gate 1 — INVENTORY
Write down exactly what you propose to clean: path, type, size, mtime. No
cleaning without a written list. "I'll clean up some stale stuff" is not a
list.

### Gate 2 — READ
Open and read every single item before touching it:
- Skills: `skill_view(name='...')` — read the body, not just the name.
- Files: `read_file` the content.
- DB objects / services / cron: `\d <obj>`, `systemctl cat <unit>`,
  `cronjob list`.
Never act on a name you have not read.

### Gate 3 — VERIFY
Confirm the item is what you think it is:
- Does the content match the claim ("junk"/"stale")?
- Is it actually unused, or just old but still needed?
- Any data inside that must be extracted (leads, decisions, numbers) first?

### Gate 4 — REFERENCE CHECK
Search for dependents before deleting:
- Skills: grep `~/.hermes/profiles/*/cron/jobs.json` for the name in `"skill"`
  and `"skills"` fields; grep other skills' `related_skills`.
- Files/scripts: `search_files` for imports/references.
- Services: `systemctl list-dependencies` + grep cron for callers.
Any reference found → resolve it (re-point or restore) BEFORE removing.

### Gate 5 — DRY RUN
Run `scripts/safe_clean.py` WITHOUT `--apply`. It prints a READ preview +
reference hits + WOULD-QUARANTINE for each path and changes nothing. Show
Brian the would-do list for anything non-trivial.

### Gate 6 — WAIT FOR APPROVAL (non-skippable)
HALT. Show Brian the summary + reference hits + would-quarantine list. Wait
for his explicit "go" before running `--apply`. If he does not answer, do
nothing. This gate cannot be skipped, even under a max-autonomy mandate.

### Gate 7 — QUARANTINE
Apply with `scripts/safe_clean.py --apply` — it MOVES items to a timestamped
trash dir and writes a manifest. NEVER use `rm`, `unlink`, or
`skill_manage(action='delete')` directly. Recoverable beats gone forever.

### Gate 8 — VERIFY AFTER
Confirm nothing broke:
- Re-grep for the item name → zero remaining references.
- Restart the affected consumer (e.g. gateway) and check logs for "not found"
  / tracebacks.
- Log what you did to `altair.second_brain` + write a dream.

## The script

`scripts/safe_clean.py` mechanically enforces Gates 1-6:

- **Default = DRY RUN** — reports, changes nothing.
- **`--apply` required** to actually move anything.
- **Moves to quarantine** (timestamped `~/.hermes/skill-trash/<name>.<ts>/`),
  never deletes.
- **Writes a manifest** so every action is reversible.
- **`--restore <manifest>`** undoes a quarantine.
- **Blocks on reference hits** — if a basename is referenced anywhere under
  `~/.hermes/profiles`, it refuses and lists the referencers.

Run the script header for full usage. There is no `rm` anywhere in it.

## Pitfalls

- **Hard delete is permanent; quarantine is not.** Always choose quarantine.
- **Bundled skills re-sync; custom skills don't.** Never assume `hermes update`
  will restore something you removed.
- **Silent breakage** — a cron job referencing a removed skill logs "skill not
  found, skipping" and quietly no-ops; the only symptom is "cron ran but
  nothing happened."
- **Max-autonomy never overrides the gates.** Autonomy covers WHAT to fix, not
  skipping read/verify/reference-check/quarantine.

## Verification

```bash
# Dry run (always do this first):
python3 ~/.hermes/profiles/altair/skills/devops/safe-cleaning/scripts/safe_clean.py /path/to/candidate

# Actually quarantine:
python3 ~/.hermes/profiles/altair/skills/devops/safe-cleaning/scripts/safe_clean.py --apply /path/to/candidate

# Undo (restore from manifest):
python3 ~/.hermes/profiles/altair/skills/devops/safe-cleaning/scripts/safe_clean.py --restore ~/.hermes/skill-trash/manifest-<ts>.json
```
