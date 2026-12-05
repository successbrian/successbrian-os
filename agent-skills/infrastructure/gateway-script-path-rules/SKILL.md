---
name: gateway-script-path-rules
title: Gateway Script Path Rules
description: Deploy cron scripts within gateway script boundaries.
version: 1.0.0
author: Altair
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Gateway Script Path Rules

## The Rule

**All cron scripts MUST reside within `HERMES_HOME/scripts/`** (resolves to `/home/agents/workspace/scripts/` on K11-Alpha). The gateway enforces this via `path.relative_to(scripts_dir_resolved)` in `altair-senior-vp-agent/cron/scheduler.py`.

Any script at `/home/successbrian/scripts/` or any path that resolves outside `/home/agents/workspace/scripts/` will be **BLOCKED** with error:

```
Blocked: script path resolves outside the scripts directory (/home/agents/workspace): '<script_path>'
```

## Why

The gateway validates every cron script before dispatch (line ~2244 in scheduler.py):

```python
scripts_dir = _get_hermes_home() / "scripts"
scripts_dir_resolved = scripts_dir.resolve()
raw = Path(script_path).expanduser()
if raw.is_absolute():
    path = raw.resolve()  # symlinks are RESOLVED here
else:
    path = (scripts_dir / raw).resolve()
path.relative_to(scripts_dir_resolved)  # raises ValueError if outside
```

**Symlinks do NOT bypass this check** — `.resolve()` follows them. A symlink at `/home/agents/workspace/scripts/foo.py` → `/home/successbrian/scripts/foo.py` will STILL be blocked if the target is outside the boundary.

## Common Pitfall

**PITFALL**: Using absolute paths under `/home/successbrian/scripts/` — this was the Sep 16 "fix" for portfolio evaluator; it worked until the gateway's HERMES_HOME resolution changed, then it failed with the exact same blocking behavior. The fix is ALWAYS `/home/agents/workspace/scripts/`.

**PITFALL**: Relative script paths in jobs.json without a workdir that matches HERMES_HOME — relative paths resolve against `scripts_dir` (HERMES_HOME/scripts), not workdir. A job with `script: "foo.py"` and `workdir: "/home/successbrian"` resolves to `/home/agents/workspace/scripts/foo.py`, NOT `/home/successbrian/foo.py`.

## Correct Deployment

1. Copy or write scripts to `/home/agents/workspace/scripts/`
2. Reference them in jobs.json by absolute path: `/home/agents/workspace/scripts/<name>.py`
3. Verify with the gate script before re-enabling a blocked job

## Verification

Run `scripts/verify-script-path.py <script_path>` to check whether a given path passes the gateway boundary check without deploying it.

See `references/validation-pattern.md` for the exact gateway code and resolution examples.
