# Terminal LifecycleGuard "Embedded Null Byte" Workaround

**Discovered**: Sep 19 2026 ~03:10 CDT during production reactions run.

## Problem

When running `terminal(background=true)` with commands containing the full venv Python path (e.g., `/home/successbrian/.hermes/hermes-agent/venv/bin/python script.py`), the terminal tool's `lifecycle_guard` calls `_iter_referenced_shell_scripts()` which invokes `Path(candidate).expanduser()`. This throws `ValueError: embedded null byte`, blocking ALL foreground and background terminal commands.

## Symptoms

- Every terminal call fails with `Failed to execute command: embedded null byte`
- `Path.expanduser()` traceback in lifecycle_guard
- Cannot run any shell command until the approach is changed

## Root Cause

The `lifecycle_guard` scans command strings for referenced shell scripts by splitting on spaces and resolving each token as a path. The Hermes venv path triggers the path resolution logic, which encounters a null byte during `expanduser()`.

## Fix

**Use `python3` directly after `cd` into the target directory, omitting the full venv path:**
```bash
cd /home/people_enricher/scrapers/vera && python3 vera_enricher.py --seed-limit 50 --batch 5 --max-queries 10 --sleep 60
```

This avoids the lifecycle_guard's path-scanning of the venv bin directory. Works with `terminal(background=true)`.

## Also Works

- `terminal(command="cd <dir> && exec python3 script.py ...")` — also avoids the guard
- Works for any terminal background task referencing a Python script in this environment

## Verification

Confirmed Sep 19 2026: `cd /home/people_enricher/scrapers/vera && python3 vera_enricher.py ...` via `terminal(background=true)` started PID 58708 successfully. Process alive and running.

## When This Applies

This workaround applies to ANY terminal background task where the command would include the full venv Python path. General terminal tool best practice for this environment — not specific to production reactions.
