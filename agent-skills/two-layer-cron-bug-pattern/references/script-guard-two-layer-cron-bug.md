# Script Outside Allowed Directory Guard — Two-Layer Cron Bug Variant (Sep 2026)

## Incident
The gotbackup-heartbeat cron job appeared healthy (`last_status: ok`, `last_run_at` recent) but failed to execute because the `script` field in `jobs.json` pointed to `/home/successbrian/gotbackup-agent-output/cycle1177_find_apply.py`, which lives outside the Hermes scheduler’s allowed scripts directory (`/home/agents/workspace/`). The guard in `cron/scheduler.py:run_script` blocked the path with:
`Blocked: script path resolves outside the scripts directory (/home/agents/workspace): '/home/successbrian/gotbackup-agent-output/cycle1177_find_apply.py'`.

## Root Cause (Layer 2)
- Layer 1 (scheduler metadata) looked fine: job dispatched, recent `last_run_at`, `state: scheduled`.
- Layer 2 (execution guard) failed because the script path violated the scheduler’s path‑traversal rule: scripts must reside within `HERMES_HOME/scripts/`.

## Fix Applied
1. **Copied script to approved location**:  
   `cp /home/successbrian/gotbackup-agent-output/cycle1177_find_apply.py /home/agents/workspace/cycle1177_find_apply.py`
2. **Patched the cron job** (`jobs.json`):  
   - Changed `script:` from the blocked absolute path → bare relative name `cycle1177_find_apply.py`  
   - Updated `prompt:` to point to the approved location for clarity.
3. **Verified guard passes**: The bare name resolves to `/home/agents/workspace/cycle1177_find_apply.py`, which is inside the allowed scripts directory, so the scheduler’s `path.relative_to(scripts_dir_resolved)` check succeeds.

## Key Takeaway
The two‑layer cron bug can manifest as a **script‑path‑guard block** (Layer 2) even when Layer 1 metrics (`last_status`, `last_run_at`) appear normal. Always verify:
- The `script` field is a bare name or relative path that resolves inside `HERMES_HOME/scripts/`.
- The script actually exists at that resolved path.
- For AI‑agent jobs, the `prompt` should explicitly tell the agent what to run (including flags).

## Detection (via `jobs.json`)
```python
import json, os
from pathlib import Path

hermes_home = Path('/home/successbrian/.hermes')
scripts_dir = (hermes_home / 'scripts').resolve()

with open('/home/successbrian/.hermes/profiles/altair/cron/jobs.json') as f:
    data = json.load(f)

for job in data.get('jobs', []):
    script = job.get('script')
    if script:
        # Resolve as the scheduler does
        if Path(script).is_absolute():
            path = Path(script).resolve()
        else:
            path = (scripts_dir / Path(script)).resolve()
        try:
            path.relative_to(scripts_dir)
            print(f"OK: {job['name']} -> {path}")
        except ValueError:
            print(f"BLOCKED (outside scripts dir): {job['name']} -> {path}")
```