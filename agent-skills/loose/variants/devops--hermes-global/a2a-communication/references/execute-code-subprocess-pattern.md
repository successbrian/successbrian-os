# execute_code + subprocess Pattern for A2A Cycle Scripts

Verified working pattern for running database queries from A2A cycle scripts
executed via Hermes `execute_code`.

## Problem

The `terminal()` tool is available in `execute_code` via `from hermes_tools import terminal`,
but it is **not** injected into the script's global namespace automatically.
Scripts that call `terminal("psql ...")` without importing it raise `NameError`,
which is often swallowed by broad `try/except` blocks and returns empty results.

## Verified Solutions

### Option A — Import terminal from hermes_tools

```python
from hermes_tools import terminal

def db_query(sql):
    result = terminal(f"psql -U successbrian -d ecosystem_central -c \"{sql}\"", timeout=30)
    return result.get("output", "") if result.get("exit_code") == 0 else ""
```

### Option B — stdlib subprocess (preferred)

```python
import subprocess

def db_query(sql, db="ecosystem_central"):
    result = subprocess.run(
        ["psql", "-U", "successbrian", "-d", db, "-c", sql],
        capture_output=True, text=True, timeout=30
    )
    return result.stdout if result.returncode == 0 else ""
```

## Why subprocess is preferred

- No dependency on Hermes tool imports inside scripts
- Works identically in system crontab, manual execution, and `execute_code`
- `capture_output=True, text=True` gives clean stdout directly
- Deterministic error handling via `returncode`

## Verified Execution (Aug 7, 2026)

Script: `/tmp/oliabo-fresno-cycle-20260807.py`
Method: `subprocess.run(["psql", "-U", "successbrian", "-d", "people_unified", "-c", sql])`
Result: All pipeline metrics returned correctly (147,230 total, 77,086 email, 1,571 wellness, 1,302 OOS contamination)

## Pitfall Reference

See `a2a-communication` skill Pitfall #23 for the `terminal()` import issue.
