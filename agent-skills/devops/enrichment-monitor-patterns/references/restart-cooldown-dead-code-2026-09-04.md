# Restart Cooldown Dead Code — Sep 4, 2026

## Finding

The `enrichment_service_monitor.py` script defines `RESTART_COOLDOWN = 600` on line 19
with a comment "10 minutes between restarts of same service", but this constant is **never
referenced** anywhere in the script's logic.

```
Line 19: RESTART_COOLDOWN = 600  # 10 minutes between restarts of same service
```

A `grep` for `RESTART_COOLDOWN` in the script returns exactly one match — the definition.
It is used nowhere in `restart_service()`, `check_and_restart_services()`, or any other
function.

## Root Cause: `restart_attempts` is non-persistent

The `restart_attempts` dict on line 302 is a **local variable** inside
`check_and_restart_services()`:

```python
def check_and_restart_services():
    restart_attempts = {}  # ← local, resets every call
    ...
```

In cron one-shot mode (`--once`), `check_and_restart_services()` is called exactly once
per invocation and then the process exits. This means:

1. `restart_attempts` resets to `{}` on every 5-minute cron invocation
2. `MAX_RESTART_ATTEMPTS = 3` limits attempts only within a single 5-minute run
3. A service that repeatedly fails across multiple cron invocations can be restarted up
   to 3 times **per run** with no cooldown between runs

## Impact

The `enrichment-service-monitor` SKILL.md claims:
- "Applies exponential backoff cooldown (10 min between restarts)"
- "Restart cooldown: 10 minutes between same-service restarts"

Neither of these is implemented. The code has no cooldown mechanism and no exponential
backoff. This is a documentation/code divergence — a future agent reading the SKILL.md
would trust a cooldown that doesn't exist.

## Fix Needed

1. **Persist restart state**: Store `restart_attempts` (with timestamps) in a Redis key
   or local state file so it survives across cron invocations.
2. **Enforce cooldown**: Before calling `restart_service()`, check if the service was
   restarted within the last `RESTART_COOLDOWN` seconds; if so, skip.
3. **Implement exponential backoff**: Increase backoff delay on each consecutive restart
   attempt (e.g., `RESTART_COOLDOWN * 2^attempts`).
4. **Remove or document**: Either implement `RESTART_COOLDOWN` or remove the dead constant
   and correct the SKILL.md.

## Evidence

- Script: `/home/successbrian/.hermes/profiles/altair/skills/devops/enrichment-service-monitor/scripts/enrichment_service_monitor.py`
  - Line 19: `RESTART_COOLDOWN = 600` (defined, unused)
  - Line 302: `restart_attempts = {}` (local, non-persistent)
  - Lines 308-331: per-cycle attempt tracking with `MAX_RESTART_ATTEMPTS`
- Sep 4, 2026 23:06:10 one-shot run: completed cleanly, no restarts triggered (all services
  either active or idle-by-design)
- Earlier runs at 09:07-09:24 showed D-Bus timeout failures when the monitor attempted to
  restart idle services — a problem the current idle-by-design check prevents, but the
  lack of cooldown means repeated failures could still cause restart storms