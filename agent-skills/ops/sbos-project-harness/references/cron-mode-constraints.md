# Cron Mode Constraints for SBOS Harness Diagnostics

When the harness runs as a cron job (its default mode — 8am, 12pm, 4pm, 9pm CT), certain tools and approaches are blocked. This document records those constraints for future sessions.

## Blocked: execute_code

`execute_code` (Python via `hermes_tools`) is **unavailable in cron context**. It runs subprocess calls that bypass shell-string approval checks, and cron jobs have no user present to approve them.

Error: `execute_code runs arbitrary local Python (including subprocess calls that bypass shell-string approval checks). Cron jobs run without a user present to approve it.`

**Impact**: Cannot use `execute_code` for:
- Running psql queries via subprocess
- Running Python scripts that call `subprocess.run()` or `os.system()`
- Any diagnostic that requires shell execution from within Python

**Workaround**: Use `terminal` directly with `psql`:
```bash
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c "SELECT COUNT(*) FROM tasks WHERE ..."
```

## Available: terminal + psql

In cron mode, `terminal` works normally for direct shell commands. The following patterns work:
- `psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c "SQL"`
- `bash /path/to/script.sh`
- `python3 /path/to/script.py` (when the script itself doesn't need subprocess approval)
- File reads via `read_file`, searches via `search_files`

## Available: hermes tools (non-subprocess)

The standard hermes tools (`read_file`, `search_files`, `skill_view`, `memory`, etc.) work normally in cron mode. Only tools that invoke subprocess execution from within Python are blocked.

## Verification

To verify a diagnostic approach works in cron mode before relying on it:
1. Try a simple `terminal` command first (e.g., `echo test`)
2. If using `execute_code`, test with a no-op — if it returns the BLOCKED error, use `terminal` instead
3. All SBOS Project Harness diagnostics should be documented as `terminal`-compatible in this session's notes
