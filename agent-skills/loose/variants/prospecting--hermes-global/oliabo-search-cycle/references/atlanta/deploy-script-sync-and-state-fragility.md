# Deployed Script Sync & Pipeline State Fragility

## Running Script Location

The cycle script `a2a-atlanta-cycle.py` lives in two places:

| Location | Purpose | Version |
|----------|---------|---------|
| `~/.hermes/profiles/oliabo-atlanta/skills/prospecting/atlanta-search-cycle/scripts/a2a-atlanta-cycle.py` | Skill source of truth | Has `pg_safe()` timeout handling |
| `/home/successbrian/a2a-atlanta-cycle.py` | Deployed copy run by cron | Must be kept in sync with source |

### Version Drift Observed (2026-07-10)

The deployed copy at `/home/successbrian/a2a-atlanta-cycle.py` had an older `pg()` function that **crashes** with `TimeoutExpired` on pipeline JOIN queries at 406K+ rows. The skill directory's version has `pg_safe()` which returns `None` on timeout instead of crashing.

**Sync action:** After updating the skill's script, copy it to `/home/successbrian/a2a-atlanta-cycle.py`:
```bash
cp ~/.hermes/profiles/oliabo-atlanta/skills/prospecting/atlanta-search-cycle/scripts/a2a-atlanta-cycle.py /home/successbrian/a2a-atlanta-cycle.py
```

## Pipeline State File Persistence

The file `~/.pipeline_state.json` tracks consecutive flat cycles, last pipeline count, and phase.

### Fragility Observed (2026-07-10)

The previous cycle (2026-07-10 21:10 UTC) reported `consecutive_zero: 5` in this file, but the file was **gone** by 23:35 UTC — confirmed by `cat ~/.pipeline_state.json` returning file-not-found.

**Possible causes:**
- Manual cleanup (rm in a prior session)
- Script crash during state-file write (partial write then abandoned)
- Another agent or cron job cleaning the home directory

**Recovery procedure:** The cycle script should check for file existence at startup and recreate it with sensible defaults if missing:
```python
import json, os
STATE_FILE = "/home/successbrian/.pipeline_state.json"

def load_pipeline_state():
    if not os.path.exists(STATE_FILE):
        return {"consecutive_zero": 0, "pipeline_total": None, "phase": "unknown"}
    with open(STATE_FILE) as f:
        return json.load(f)

def save_pipeline_state(state):
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)
```

### Sibling-Subeagent Collision on State File Writes

When multiple city-scout profiles write to `~/.pipeline_state.json`, they can race. On 2026-07-11, `oliabo-atlanta` got:

```
was modified by sibling subagent '<uuid>' but this agent never read it.
```

The file is a **shared path** — all profiles write to the same location. While the collision window is small (~0.5s), two scouts running simultaneous cron cycles can overwrite each other's state.

**Recommended fix:** Restructure the state file with per-agent keys so scouts don't compete:
```json
{
  "oliabo_atlanta": {"total": 407876, "consecutive_zero": 0, ...},
  "oliabo_chicago": {"total": 12345, ...}
}
```

Until restructured, the script is safe to use — lost updates re-initialize on the next cycle.

### State File Shape

```json
{
  "pipeline": "oliabo_atlanta",
  "total": 406626,
  "status": "all_suspect",
  "events_total": 14,
  "events_active": 13,
  "consecutive_zero_new_leads": 6,
  "consecutive_zero_new_events": 6,
  "pipeline_phase": "plateau",
  "last_updated": "2026-07-10T23:35:33Z"
}
```
