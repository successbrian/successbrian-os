# holehe --fix-holehe Self-Match Bug

**Discovered:** Sep 19 2026 ~16:54 CDT

**Symptom:** `python3 production_reactions.py --fix-holehe` exits with code -1, no output.

**Root cause:** `pgrep -f holehe` (line 302 of production_reactions.py) matches the invoking process itself because `--fix-holehe` appears in the Python process's own command line. The function then sends `kill -HUP` to its own PID, killing itself before completing.

**Fix (when patching script):** Exclude own PID from pgrep results, or use a more specific pattern. Example:
```python
import os
this_pid = os.getpid()
pids = [p for p in pids if int(p) != this_pid]
```
Also note: `pgrep -f holehe` also matches the bash wrapper from terminal tools, so exclude parent processes too.

**Verification:** Run `pgrep -af holehe` while running `--fix-holehe` — if it returns the production_reactions.py process itself, the bug is present.
