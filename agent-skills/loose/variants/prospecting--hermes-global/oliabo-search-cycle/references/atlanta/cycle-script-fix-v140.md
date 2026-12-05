# Canonical Cycle Script Bug Fix (v1.40.0)

Fixed July 6, 2026 after `scripts/a2a-cycle.py` crashed with `NameError` during a scheduled cron run.

## Bugs Found

### Bug 1: Undefined variable references (NameError)

The `agents/register` call at line ~108 referenced three variables that weren't defined until ~30 lines later:

```python
# Line ~108 — CRASH: near_misses, near_misses_not_ours, near_misses_claimed don't exist yet
reg = rpc("agents/register", {
    "agentId": AGENT,
    "near_misses": near_misses + near_misses_not_ours,      # NameError
    "variants_claimed": len(near_misses_claimed)             # NameError
})

# ...

# Line ~140 — defined too late
near_misses = [aid for aid in agents_known ...]
near_misses_not_ours = []
near_misses_claimed = [...]
```

### Bug 2: Typo in report template

At line ~276 (the saved Markdown report `f-string`):

```python
# Was: 
- **Near-miss variants:** {near_misses + near_misses_not_merged}
# Should be:
- **Near-miss variants:** {near_misses + near_misses_not_ours}
```

## Fix Applied

The script was replaced entirely with a clean working version at the same path:
`/home/successbrian/.hermes/profiles/oliabo-atlanta/skills/prospecting/atlanta-search-cycle/scripts/a2a-cycle.py`

The replacement script:

1. **Defines near-miss variables at module scope** before registration, not inside a control-flow block
2. Uses `SequenceMatcher` with stripped hyphens (`.lower().replace("-","")`) for robust variant detection — catches insertions like `olliabo-atlanta` that substring checks miss
3. **Validates orchestrators** against `rpc.discover` known-agent list before attempting `message/send`
4. **Handles dual hub response shapes** — `hub/status` returns either nested (`agents.total`) or flat (`agents_total`) depending on hub version
5. **Uses absolute paths** for report output (`/home/successbrian/.hermes/profiles/oliabo-atlanta/cycle-reports/`) — avoids `Path.home()` misresolution under Hermes cron
6. Adds `status=active` to heartbeat params

## Prevention

When modifying the cycle script, ensure:
- All variables used in `agents/register` params are defined **before** that call
- `f-string` variable references are spell-checked against the actual variable names
* The report template matches variable names exactly — `near_misses_not_ours` not `near_misses_not_merged`

## Related Skills

- `a2a-communication` — A2A hub protocol, message/send/poll/ack patterns, spurious -32004 heartbeat error
