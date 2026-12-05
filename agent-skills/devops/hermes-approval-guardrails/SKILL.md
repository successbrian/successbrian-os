---
name: hermes-approval-guardrails
description: "Use when auditing/fixing Hermes approval guardrails."
version: 1.0.0
author: altair
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [hermes, approvals, security, command_allowlist, tirith, yolo, guardrails]
    related_skills: [destructive-change-safety, safe-cleaning, llm-configuration-verification]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Hermes Approval Guardrails

**Trigger:** Use when a destructive command (rm, sudo, tee, config edit) was
auto-approved when it should have prompted, or when auditing/locking down
Hermes's command-approval security policy.

**Why this exists:** On 2026-09-15 an investigation into auto-approved
`rm -rf` commands found the real override mechanism is `command_allowlist`,
not the obvious `approvals.mode`/tirith/yolo switches. This maps all four so
the next audit starts at the right place instead of re-reading source.

## The four mechanisms (and what actually bypasses what)

| Mechanism | Config key | Default | Effect |
|-----------|-----------|---------|--------|
| Approval mode | `approvals.mode` | `smart` | `manual`=always prompt; `smart`=auto-approve low-risk, deny high-risk, prompt uncertain; `off`=yolo |
| Allowlist override | `command_allowlist` | `[]` | ABSOLUTE OVERRIDE — listed categories skip tirith AND mode |
| Pre-exec scanner | `security.tirith_enabled` | `true` | tirith binary scans command content before exec (auto-installs from github.com/sheeki03/tirith) |
| YOLO | `--yolo` / `HERMES_YOLO_MODE` | off | bypasses all dangerous-command approvals |

Three ways a destructive command auto-approves: `approvals.mode=off`, `--yolo`,
or a matching `command_allowlist` entry. Tirith is a scanner, NOT an override —
`command_allowlist` is what silently bypasses both tirith and the mode.

## Audit + fix (run when destructive commands auto-approve)

```bash
HERMES_PROFILE=<profile> hermes config get approvals.mode        # manual/smart/off
HERMES_PROFILE=<profile> hermes config get command_allowlist     # should be []
HERMES_PROFILE=<profile> hermes config get security.tirith_enabled  # should be true
# yolo check:
ps aux | grep -i -- --yolo; grep -iE 'yolo|HERMES_YOLO' <gateway-unit-file>

# Fix:
HERMES_PROFILE=<profile> hermes config set approvals.mode manual
HERMES_PROFILE=<profile> hermes config set command_allowlist '[]'
```

## Key facts (verified against source)

- **Config cache is mtime-keyed** (approval.py ~L278): config writes take effect
  MID-SESSION, no restart needed. Deliberate — so a stale in-memory policy
  can't hide a flipped mode.
- **Path sensitivity, not "any rm"**: Hermes flags danger by PATH. `rm -rf
  /tmp/scratch` does NOT prompt. It DOES flag: `rm -rf /` (root fs), `rm -rf ~`
  / `$HOME` (home dir), system dirs (/etc), and sensitive-path writes (`.env`,
  `config.yaml`, `.ssh`, shell rc, credential files). See `approval.py`
  `DANGEROUS_PATTERNS` (~L692) and the hardline blocklist (~L349).
- **`smart` mode still auto-approves low-risk destructive commands** (e.g.
  `rm -rf /tmp/x`). Only `manual` forces a prompt on every flagged command.
  Clearing `command_allowlist` is necessary but not sufficient — flip mode to
  `manual` if you want every flagged command to halt.
- **`hermes config set command_allowlist '[]'`** may store the literal string
  `'[]'` in YAML; `hermes config get` parses it back to `[]` (round-trips
  correctly). Leave as-is. Never hand-edit config.yaml — a stray indent
  corrupts the live gateway — always `hermes config set`.

## Verify the guardrail is live

The terminal tool result carries an `approval` field only when a command IS
flagged:
- "auto-approved by smart approval" → smart mode let it through.
- "Command required approval (...) and was approved by the user" → manual mode.

Harmless probe: run a `grep` whose PATTERN contains the literal `rm -rf`
string (the flag regex matches it as data) and watch the approval field flip
after `hermes config set approvals.mode manual`.

## Source locations

- `tools/approval.py` — modes, `command_allowlist`, `DANGEROUS_PATTERNS`, hardline blocklist.
- `tools/tirith_security.py` — tirith pre-exec wrapper; `security.tirith_*` keys.
- `hermes_cli/config_defaults.py` — defaults (tirith_enabled: true, etc.).
- `hermes_cli/_parser.py` / `main.py` — `--yolo` flag.

## Relationship to other skills

The bundled `hermes-agent` skill has `references/security-privacy.md` covering
`approvals.mode` at a high level; this skill adds the `command_allowlist`
override, mtime-keyed cache, and path-sensitivity specifics it does not call
out. For the PROCEDURAL side (read/verify/quarantine before delete), see
`destructive-change-safety` and `safe-cleaning`.
