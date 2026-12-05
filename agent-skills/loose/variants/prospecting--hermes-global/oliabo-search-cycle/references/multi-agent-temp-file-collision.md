# Multi-Agent /tmp File Collision

**Observed:** Jul 14, 2026 — During the first `oliabo-fresno` cycle, two
sibling subagents simultaneously wrote to `/tmp/oliabo-fresno-cycle.py`,
overwriting each other's content.

## The Problem

When multiple Hermes agents (or subagents spawned via `delegate_task`) run
concurrently and write cycle scripts to the same `/tmp/<agent-name>-cycle.py`
path, the last writer wins. The earlier version is silently destroyed.

This causes:
- **Corrupted execution** — the agent runs a script it didn't write, with
  different orchestrator lists, pipeline configs, or RPC logic
- **Silent failure** — no error is raised; the new script's output replaces
  the old. The agent may think it succeeded with its own version when it
  actually ran a sibling's
- **Debugging headaches** — the file on disk doesn't match what the agent
  thinks it wrote. Re-reading the file after write reveals the mismatch,
  but only if you check

## Detection

If Hermes surfaces a warning like:

```
/tmp/oliabo-fresno-cycle.py was modified by sibling subagent '<uuid>'
but this agent never read it. Read the file before writing to avoid
overwriting the sibling's changes.
```

This means a sibling subagent wrote to the file between the `write_file`
tool call and the `terminal()` execution. **Always read back the file
before executing** to verify it's still your version.

## Prevention

### Option 1: Unique Temp File Names (Recommended)

Include a timestamp or UUID in the temp filename so each agent instance
writes to its own path:

```python
# Instead of:
SCRIPT = "/tmp/oliabo-fresno-cycle.py"

# Use:
import time
SCRIPT = f"/tmp/oliabo-fresno-cycle-{int(time.time())}.py"
```

Or pass a unique suffix down from the parent context.

### Option 2: Write to Agent-Specific Directory

Use a directory tied to the agent profile or session:

```python
SCRIPT = f"/tmp/{AGENT}-cycle-{os.environ.get('HERMES_SESSION_ID', 'unknown')}.py"
```

### Option 3: Execute Without a File (Not Possible in Cron Mode)

In cron mode (`cron_mode: deny`), inline Python execution is blocked by
Tirith. File-based execution is the only option, so temp file naming is
critical.

## Does Not Replace Script Sync

This is a runtime coordination issue, separate from the deployed-script
sync fragility documented in `references/atlanta/deploy-script-sync-and-state-fragility.md`.
Even if cycle scripts are properly synced to the profile, concurrent agent
runs within the same session still collide on shared temp names.

## Cross-Reference

The `a2a-communication` skill pitfall #14 also documents this issue in the
context of cron-mode security blocks. The sibling-collision sub-section there
covers the same root cause from the hub's perspective (the file write vs.
execute window). Treat both as authoritative — this file provides the Fresno-specific
reproduction and the unique-filename workarounds; the a2a-communication skill
provides the cron-mode context.
