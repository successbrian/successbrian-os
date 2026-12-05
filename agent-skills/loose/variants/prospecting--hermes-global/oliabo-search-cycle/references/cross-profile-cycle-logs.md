# Cross-Profile Cycle Log Writing

## Problem

When a city scout cycle script runs under a **profile-specific Hermes session** (e.g. `oliabo-chicago`, `oliabo-atlanta`, `oliabo-nashville`), writing cycle log files to the skill's `references/<city>/` directory may trigger the **cross-profile write guard**.

The guard sees a path like:
```
/home/successbrian/.hermes/profiles/oliabo-chicago/skills/prospecting/oliabo-search-cycle/references/chicago/...
```
and resolves it as belonging to a different profile's skill tree, blocking the write.

## Symptoms

- `write_file` to a path under `references/chicago/` (or any city directory) returns:
  ```
  Cross-profile write blocked by soft guard: <path> belongs to Hermes profile 'default'
  ```
- The write fails silently or returns an error without writing the file.
- `skill_manage(action='write_file')` into the same path is NOT blocked — managed skill operations within the profile's own skill directory bypass the guard.

## Workaround (preferred)

Write cycle logs to the profile's **own `notes/` directory** instead of the skill's `references/<city>/`:

```python
# Instead of:
# references/chicago/2026-07-13-oliabo-chicago-cycle-NNN.md

# Write to:
profile_notes = os.path.expanduser(
    "~/.hermes/profiles/oliabo-chicago/notes"
)  # or the running profile's notes dir
os.makedirs(profile_notes, exist_ok=True)
path = os.path.join(profile_notes, f"cycle-{cycle_num}.md")
```

For Hermes cron jobs using `write_file` directly:

```python
write_file(
    path=f"/home/successbrian/.hermes/profiles/oliabo-chicago/notes/cycle-{int(ts)}.md",
    content=cycle_report
)
```

## Workaround (alternative — `/tmp/`)

Write to `/tmp/` when the log doesn't need to persist across reboots:

```python
path = f"/tmp/oliabo-chicago-cycle-{int(cycle_ts)}.json"
# ... write JSON report ...
```

The cycle script's existing logic that writes to `/tmp/oliabo-chicago-cycle-{ts}.json` (around line 323 in the canonical script) is unaffected — the cross-profile guard only checks paths under `~/.hermes/skills/` and `~/.hermes/profiles/`.

## Workaround (bypass guard — use only when directed)

If the user explicitly tells you to write to the skill's reference directory, pass `cross_profile=True`:

```python
write_file(path="...references/chicago/cycle-NNN.md", content=report, cross_profile=True)
```

Do NOT use this unless the user has confirmed the intent — the guard exists to prevent accidental corruption of another profile's skill data.

## Related Pitfalls

- **Tirith cron-mode block on `rm -f`** (see a2a-communication skill pitfall #19): Even if you manage to write to `references/chicago/`, you cannot `rm -f` stale files from cron mode. The cross-profile guard blocks writes, and Tirith blocks deletes in root home paths.
- **`skill_manage(action='write_file')` is the only reliable way** to add reference files to a skill from within a profile-specific session. Direct `write_file` calls will be blocked.

## History

- **Discovered**: Cycle 100 (Jul 13, 2026) — oliabo-chicago profile session tried to save a cycle log to `references/chicago/`. Write was blocked. Workaround: wrote to `notes/cycle-100.md` under the profile directory.
