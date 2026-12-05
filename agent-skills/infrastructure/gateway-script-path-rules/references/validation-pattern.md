# Gateway Validation Pattern — Script Path Resolution

Source: `/home/successbrian/altair-senior-vp-agent/cron/scheduler.py` ~line 2244.

## Code

```python
scripts_dir = _get_hermes_home() / "scripts"
scripts_dir.mkdir(parents=True, exist_ok=True)
scripts_dir_resolved = scripts_dir.resolve()

raw = Path(script_path).expanduser()
if raw.is_absolute():
    path = raw.resolve()
else:
    path = (scripts_dir / raw).resolve()

try:
    path.relative_to(scripts_dir_resolved)
except ValueError:
    return False, (
        f"Blocked: script path resolves outside the scripts directory "
        f"({scripts_dir_resolved}): {script_path!r}"
    )
```

## Key Behaviors

1. **`.resolve()` is called on ALL paths** — absolute paths are resolved to real filesystem paths, following symlinks. Symlinks do NOT bypass the check.
2. **`_get_hermes_home()`** returns `_hermes_home or get_hermes_home()` — dynamically resolved per-profile at call time (cron is per-profile by design, #4707). Do NOT assume a fixed value.
3. **On K11-Alpha**, HERMES_HOME resolves to `/home/agents/workspace`, making the scripts directory `/home/agents/workspace/scripts/`.
4. **Relative paths** resolve against `scripts_dir` (HERMES_HOME/scripts), NOT against the job's `workdir` field.

## Resolution Examples

| Script path | Resolves to | Passes? |
|------------|-------------|---------|
| `foo.py` (relative) | `/home/agents/workspace/scripts/foo.py` | Yes |
| `/home/agents/workspace/scripts/foo.py` | `/home/agents/workspace/scripts/foo.py` | Yes |
| `/home/successbrian/scripts/foo.py` | `/home/successbrian/scripts/foo.py` | **NO** |
| `/home/agents/workspace/scripts/symlink.py` → `/home/successbrian/scripts/foo.py` | `/home/successbrian/scripts/foo.py` | **NO** (resolve follows symlink) |

## Deployment Rule

All scripts referenced by cron jobs must physically exist at:
`/home/agents/workspace/scripts/<name>.py`

Any other location will be blocked by the gateway, regardless of whether the file exists, is executable, or works when run manually.
