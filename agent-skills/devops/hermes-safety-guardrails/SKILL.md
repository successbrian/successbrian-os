---
name: hermes-safety-guardrails
description: "Use to audit or harden Hermes approval/safety config."
version: 1.0.0
author: Altair
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [hermes, security, approvals, tirith, command-allowlist, yolo, guardrails, hardening]
    related_skills: [safe-cleaning, destructive-change-safety, llm-configuration-verification]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Hermes Safety Guardrails

**Trigger:** Use when (a) a shell command auto-approved without prompting and
you need to know why, (b) Brian asks to "lock down" or harden Hermes
permissions, (c) you must verify the approval/safety guardrails are active, or
(d) destructive commands are not pausing for review.

**Authority:** Altair (VP Infrastructure). Verified against Hermes source
(`tools/approval.py`, `tools/tirith_security.py`) + live config — not guesses.

## The Approval Stack (mental model)

A shell command passes through layers before it runs. When a destructive
command runs without prompting, the cause is usually ONE specific layer, not
"the guardrails are off":

1. **Tirith pre-exec scanner** — content-level danger scan via a subprocess
   binary (github.com/sheeki03/tirith), auto-installs to `$HERMES_HOME/bin/tirith`.
   Config lives under `security.tirith_enabled` (default true), `tirith_path`,
   `tirith_fail_open` (default true — fail-open prevents agent hangs).
2. **Dangerous-command patterns** (`DANGEROUS_PATTERNS` in approval.py) —
   regex rules for recursive delete, root/home/system-dir delete, sensitive-path writes.
3. **approvals.mode** — `smart` / `manual` / `off`.
4. **command_allowlist** — ABSOLUTE OVERRIDE: entries auto-approve matching
   commands, bypassing tirith + mode.
5. **yolo** — `--yolo` flag, `HERMES_YOLO_MODE=1`, or `/yolo` toggle; bypasses
   everything except the hardline blocklist.
6. **Hardline blocklist** — catastrophic commands (rm -rf /, system dirs, disk
   wipe, poweroff) that block even under yolo.

## Key Verified Facts

- **command_allowlist is the #1 silent culprit for "auto-approved" destructive
  commands.** It holds human-readable category strings ("delete in root path",
  "sudo with combined-flag privilege escalation", "stop/restart system service")
  that pre-approve matching commands. Clearing it is usually THE fix — not
  changing approvals.mode, not disabling yolo. (A prior audit wrongly blamed
  tirith/yolo; the actual override was command_allowlist.)
- **Config is mtime-keyed — approval config changes take effect MID-SESSION.**
  approval.py re-reads the cache on write (`~L278`: "the config cache is
  mtime-keyed so a write takes effect mid-session"). No restart needed for
  `approvals.mode`, `command_allowlist`, or `security.tirith_enabled`.
- **approvals.mode semantics:** `smart` = auto-approve low-risk once, deny
  high-risk, prompt uncertain (default); `manual` = always prompt on flagged
  commands; `off` = skip everything (== yolo).
- **Danger is PATH-sensitive, NOT "any rm".** `rm /tmp/scratch` or
  `rm -rf /tmp/x` is below the danger threshold and will NOT prompt even in
  manual mode. What IS gated: rm -rf / (root fs), rm -rf ~ / $HOME (home dir),
  system dirs, and sensitive-path writes (.env, config.yaml, .ssh, shell rc,
  credential files). Don't read a temp-file rm running clean as "guardrails broken."
- **The key is `security.tirith_enabled`, not `tirith.enabled`** (common confusion).

## Audit (verify guardrails are on)

```bash
P=altair   # or the profile under test
HERMES_PROFILE=$P hermes config get approvals.mode
HERMES_PROFILE=$P hermes config get security.tirith_enabled
HERMES_PROFILE=$P hermes config get command_allowlist
# yolo check (no --yolo flag, no env override):
ps aux | grep -iE 'hermes|gateway' | grep -ioE '\-\-yolo'
tr '\0' '\n' < /proc/$(pgrep -f "hermes -p $P" | head -1)/environ | grep -iE 'yolo|approval|tirith'
ls -la ~/.hermes/bin/tirith   # binary present?
```

## Hardening (force prompt on dangerous commands)

```bash
HERMES_PROFILE=$P hermes config set command_allowlist '[]'   # clear absolute overrides
HERMES_PROFILE=$P hermes config set approvals.mode manual    # always prompt on flagged
# leave security.tirith_enabled=true (default) and tirith_fail_open=true (prevents hangs)
```

## Pitfalls

- Never hand-edit config.yaml — use `hermes config set`; a stray indent corrupts it and breaks the live gateway.
- command_allowlist entries are category descriptions, not raw command strings.
- The auxiliary "smart approval" LLM can fail-open on provider credit errors
  (openrouter/nous "payment/credit error"), which looks like auto-approval.
  Manual mode does not depend on the aux LLM.
- A project-level config can override global ~/.hermes/config.yaml — check for a
  double-nested config when auditing a profile.
- Clearing command_allowlist + manual mode means routine ops (systemctl, sudo)
  now prompt; cron jobs with no user present get BLOCKED (safe), not auto-approved.
