---
name: destructive-change-safety
description: "Use before deleting or batch-modifying skills, files."
version: 1.0.0
author: Altair
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [safety, deletion, cleanup, skills, quarantine, destructive, guardrail]
    related_skills: [skill-library-maintenance, safe-data-purge, second-brain]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Destructive Change Safety

**Trigger:** Use BEFORE deleting or batch-modifying any shared/resource object —
skills, files, config files, database objects, systemd units, cron jobs, or
services. Especially when the change is batched (more than one item).

**Why this exists:** On 2026-09-13, under a "maximum autonomy" mandate, I
mass-deleted ~50-60 skills in one burst without reading them. I swept up
legitimate skills (including `hermes-agent`, which 119 cron jobs depended on)
alongside genuine junk. It broke silently for 2 days. This skill exists so
that never happens again.

## The Rule (Brian-locked)

**Never batch-delete or batch-modify without reading each item and checking
references first.** Always quarantine. Always verify.

## Mandatory Checklist

Do ALL of these, in order, before and during any destructive change:

### 1. READ before delete
For EVERY item, load and read it before touching it:
- Skills: `skill_view(name='...')` — read the SKILL.md body, not just the name.
- Files: `read_file` the actual content.
- DB objects / services / cron: inspect the definition (`\d`, `systemctl cat`,
  `cronjob list`) before removing.
- Never delete by name alone, never from a list you haven't opened.

### 2. REFERENCE CHECK (non-negotiable)
Search for what depends on the item before deleting:
- Skills → grep `~/.hermes/profiles/*/cron/jobs.json` for the skill name in
  `"skill"` and `"skills"` fields; grep other skills' `related_skills`.
- Files/scripts → `search_files` across the repo for imports/references.
- Services → `systemctl list-dependencies` + grep cron jobs that call it.
- If ANY reference exists, STOP and resolve it (re-point or restore) BEFORE
  deleting. Deleting a referenced skill makes jobs skip silently at fire time.

### 3. QUARANTINE, don't hard-delete
- Move to `~/.hermes/skill-trash/<name>.<timestamp>/` instead of
  `skill_manage(action='delete')` or `rm`. Recovery beats gone forever.
- Only after the item has sat in quarantine and been confirmed unneeded for a
  reasonable window do you consider permanent removal — and only for items you
  verified have zero references.

### 4. ONE AT A TIME for batches
- If deleting >1 item, do them SEQUENTIALLY, not in a parallel burst.
- Report the full before/after list to Brian for anything beyond a single
  trivial item.
- Never fire a batch of `skill_manage delete` / `rm` calls in one turn.

### 5. VERIFY after
- After each deletion (or the whole batch), confirm nothing broke:
  - Re-grep for the item name; confirm zero remaining references.
  - Restart/reload the affected consumer (e.g. gateway) and check logs for
    "not found" / tracebacks.
  - Confirm the consumer's "skill not found" / import errors are gone.

## Pitfalls

- **`skill_manage delete` is permanent** — there is no trash/undo. Quarantine
  by moving the directory instead when you want recoverability.
- **Bundled skills re-sync** — some deleted bundled skills (claude-code, codex,
  airtable, notion, etc.) get auto-restored by `hermes update`; custom skills
  do NOT. Don't assume a later update will save you.
- **Silent breakage** — a deleted skill referenced by cron jobs does NOT error
  loudly; the scheduler logs "skill not found, skipping" and the job quietly
  no-ops. The only symptom may be "cron ran but nothing happened."
- **Max-autonomy does NOT override this** — autonomy covers WHAT to fix, not
  skipping the read/reference-check/quarantine steps. Even under "act without
  asking," you still read and check before you destroy.

## Verification

```bash
# Before deleting skill 'foo':
grep -rl '"foo"' ~/.hermes/profiles/*/cron/jobs.json   # cron references?
grep -rl 'foo' ~/.hermes/profiles/*/skills/*/SKILL.md  # cross-skill references?

# Quarantine instead of delete:
mkdir -p ~/.hermes/skill-trash/foo.$(date +%s)
mv ~/.hermes/profiles/altair/skills/<cat>/foo ~/.hermes/skill-trash/foo.$(date +%s)/

# After: confirm zero references remain and the consumer is healthy.
```
