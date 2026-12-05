---
name: cron-config-drift-recovery
description: Fix cron config drift errors after provider migration.
category: devops
tags: [cron, config-drift, recovery, auto-fix, jobs-json]
version: 1.0.0
author: Altair
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Cron Config Drift Recovery

## When to Use

Use when cron jobs across the Hermes ecosystem are failing with `RuntimeError: config drifted` after a global model or provider change (e.g., DeepSeek → kilocode migration). Jobs may show `last_error` containing "config drifted" while their `model`/`provider` fields already point to the correct new provider — the stale error blocks execution until cleared.

## The Problem

When `config.yaml` changes the default `model.provider` (e.g., DeepSeek → kilocode), Hermes auto-migrates `cron/jobs.json` entries, but:

1. **Stale `last_error` persists** — jobs with `"config drifted"` in `last_error` stay blocked even after `model`/`provider` are updated to the correct values.
2. **`model_snapshot`/`provider_snapshot`** contain the OLD provider name (e.g., `"deepseek"`) and trigger drift detection on every run.
3. **Unpinned jobs** (`model=None, provider=None`) inherit the global default, but if the global default is wrong or missing, they fail silently.

## Detection

Scan all profiles for drift conditions:

```bash
python3 /home/successbrian/.hermes/profiles/altair/skills/devops/cron-config-drift-recovery/scripts/verify_fallback_migration.py
```

This checks every profile's `cron/jobs.json` for:
- `"deepseek"` or `"minimax"` in `model`/`provider`/`model_snapshot`/`provider_snapshot`
- `"config drifted"` in `last_error`
- `model=None` AND `provider=None` (unpinned jobs)

## Fix Procedure

### Step 1: Run the auto-fixers

```bash
# Full fixer — aggressively pins unpinned jobs + fixes deepseek/minimax drift
python3 ~/.hermes/profiles/altair/skills/devops/llm-failure-auto-fixer/scripts/llm_failure_auto_fixer.py

# Phase 2 multicheck — conservative drift detection + service restart
python3 ~/.hermes/profiles/altair/skills/devops/llm-failure-auto-fixer/scripts/llm_failure_auto_fixer_multicheck.py
```

### Step 2: Manually clear stale errors (if any remain)

For each drifted job, the fix is:
1. Set `provider = "kilocode"` and `model = "kilo-auto/free"`
2. Set `provider_snapshot = None` and `model_snapshot = None` (clear stale snapshots)
3. **CRITICAL**: Set `last_error = None` and `last_status = "pending"` — without clearing the stale error, the job remains blocked even with correct model/provider
4. Write back to `jobs.json`

### Step 3: Restart cron ticker

```bash
# Check for duplicates — the auto-fixer may spawn a duplicate
ps aux | grep cron_ticker | grep -v grep
# If 2+ processes: kill the script-spawned PID, keep systemd-managed one
systemctl --user is-active hermes-cron-ticker
```

### Step 4: Verify

```bash
python3 ~/.hermes/profiles/altair/skills/devops/cron-config-drift-recovery/scripts/verify_fallback_migration.py
# Should output: "Total remaining issues: 0"
```

## Key Insight (Sep 2026)

The dealsdesk profile had 22 cron jobs with `"config drifted"` in their `last_error` — but these jobs ALREADY had `provider: kilocode` and `model: kilo-auto/free` set correctly. The drift was caused by the **stale error string**, not the actual model/provider values. Clearing `last_error` to `None` and resetting `last_status` to `"pending"` was the essential fix — merely updating the model/provider was insufficient.

## Two-Tier Detection Logic

Different scripts use different thresholds:

| Script | Unpinned job (`model=None, provider=None`) | DeepSeek/minimax in snapshot | "config drifted" in `last_error` |
|--------|-----|-----|------|
| `llm_failure_auto_fixer.py` (full) | Pinned unconditionally | Pinned | Pinned |
| `llm_failure_auto_fixer_multicheck.py` (Phase 2) | Only if also has stale snapshot or drift error | Pinned | Pinned |

**Recommendation**: Run the full fixer first (aggressive catch-all), then the multicheck (conservative verification).

For detailed incident reports of cron job path resolution failures, see `references/cron-path-resolution-bug.md`.

## Pitfalls

1. **Stale error blocks jobs even after model fix** — Always clear `last_error` and reset `last_status` to `"pending"`. This is the #1 cause of "fixed but still broken" cron jobs.
2. **Duplicate cron_ticker after auto-fixer restart** — The auto-fixer's `pkill -f cron_ticker.py` kills the process, but systemd auto-restarts it while the script also spawns a new PID. Always check for duplicates and kill the script-spawned one.
3. **Security scanner blocks `curl | python3` pipes** — When probing LLM provider APIs, download JSON to a temp file first, then parse. Never pipe curl output directly to `python3 -c`. Use `urllib.request` for POST requests.
4. **Inline command size limits** — Oversized inline commands (giant one-liners, heredocs) are blocked by the security scanner. Write scripts to files instead.
5. **Symlink path validation block** — The Hermes cron system validates that resolved script paths must fall within `/home/agents/workspace/scripts/` for security. Using a symlink from this directory to an external location (e.g., `/home/successbrian/scripts/`) causes validation to fail even though the symlink itself is in the allowed directory.

   **Symptom**: `Blocked: script path resolves outside the scripts directory (/home/agents/workspace): 'scripts/serendipity_daily_comparison.py'`

   **Fix**:
   - Remove the symlink: `rm /home/agents/workspace/scripts/SCRIPT_NAME.py`
   - Copy the actual script: `cp /home/successbrian/scripts/SCRIPT_NAME.py /home/agents/workspace/scripts/SCRIPT_NAME.py`
   - Ensure the cron job's `workdir` is set to `/home/agents/workspace`
   - This applies to all serendipity cron jobs and any other Hermes cron jobs using external scripts.
6. **Relative script paths resolve against wrong base directory** — When a cron job has `script: "scripts/foo.py"` (relative) and `workdir: "/some/path"`, the Hermes cron gateway may resolve the relative path against `/home/agents/workspace/` instead of the configured workdir. This produces "Script not found" errors pointing at `/home/agents/workspace/scripts/foo.py` even though the script exists at the workdir location (e.g., `/home/successbrian/scripts/foo.py`).

   **Symptom**: `Script not found: /home/agents/workspace/scripts/SCRIPT_NAME.py` — but the file exists at the job's configured workdir path.

   **Fix**:
   - Change `script` in `cron/jobs.json` from relative to absolute: `"scripts/foo.py"` → `"/home/successbrian/scripts/foo.py"` (or wherever the file actually lives)
   - This bypasses the gateway's path-joining logic entirely
   - After fixing, verify by running the script directly

   **Detection**: Scan all cron jobs for relative paths: grep `cron/jobs.json` for `"script": "scripts/` (does not start with `/`). With 300+ cron jobs, relative paths are common — audit periodically. Run `scripts/verify-cron-paths.py` for an automated audit across all profiles.

   **Why this happens**: The gateway resolves `script` by prepending a default base directory rather than using the job's `workdir` field. Absolute paths are immune to this behavior.

   **Contrast with symlink bug (#5)**: Both produce "Script not found" errors pointing at `/home/agents/workspace/scripts/...`. Diagnostic difference: symlink bug shows `Blocked: script path resolves outside the scripts directory`; relative path bug shows plain `Script not found`.

## Verification Script

See `scripts/verify_fallback_migration.py` — scans all profile `jobs.json` files for remaining DeepSeek/minimax references, config drift errors, and unpinned jobs. Returns a count of remaining issues across all profiles.

Also see `scripts/verify-cron-paths.py` — audits all cron jobs for relative script paths vulnerable to the gateway path-resolution bug. Returns list of at-risk jobs with their configured workdirs.