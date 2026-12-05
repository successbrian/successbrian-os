# Python sys.path Resolution for Ecosystem Scripts

When writing companion scripts that import from the shared `lib/` package (`from lib.db_connect import ...`), the correct `sys.path` setup depends on whether the script lives inside or outside `lib/`.

## The Rule

| Script location | SCRIPT_DIR | What to insert on sys.path |
|-----------------|-----------|----------------------------|
| Inside `lib/` (e.g., `/home/dealsdesk/scripts/lib/librarian.py`) | `/home/dealsdesk/scripts/lib` | `os.path.join(SCRIPT_DIR, '..')` → `/home/dealsdesk/scripts` |
| Outside `lib/` (e.g., `/home/dealsdesk/scripts/_wb_learning.py`) | `/home/dealsdesk/scripts` | `SCRIPT_DIR` itself → `/home/dealsdesk/scripts` |

Both resolve to `/home/dealsdesk/scripts` so `import lib.db_connect` finds `/home/dealsdesk/scripts/lib/db_connect.py`.

## Correct Pattern (script outside `lib/`)

```python
import sys, os
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)  # NOT os.path.join(SCRIPT_DIR, '..')
from lib.db_connect import db_execute
```

## Common Mistake (one level too high)

```python
# WRONG when script is outside lib/ — goes to /home/dealsdesk instead of /home/dealsdesk/scripts
sys.path.insert(0, os.path.join(SCRIPT_DIR, '..'))
# ModuleNotFoundError: No module named 'lib.db_connect'
```

## Why `librarian.py` Works

`librarian.py` lives at `/home/dealsdesk/scripts/lib/librarian.py`. Its `SCRIPT_DIR` is `/home/dealsdesk/scripts/lib`, and `..` correctly points to `/home/dealsdesk/scripts` which contains the `lib/` package.

## Debugging Checklist

If `from lib.db_connect import ...` fails with `ModuleNotFoundError`:
1. Print `os.path.dirname(os.path.abspath(__file__))` — does it point to the script's actual directory?
2. Check what you're inserting into sys.path — is `/home/dealsdesk/scripts` (the directory containing `lib/`) on it?
3. Verify `lib/__init__.py` and `lib/db_connect.py` exist at that path.
4. Confirm the venv is activated: `source /home/dealsdesk/.venv/bin/activate`.
