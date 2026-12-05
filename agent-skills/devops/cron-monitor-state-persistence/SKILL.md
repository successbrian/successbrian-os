---
name: cron-monitor-state-persistence
description: "Use when cron restarts storm without persisted cooldowns."
version: 1.0.0
tags: [cron, monitoring, restart, cooldown, state-persistence, reliability]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Cron Monitor State Persistence

## Purpose

When a monitoring script runs in one-shot mode (`--once`) from cron, it cannot
rely on in-memory state (local variables) to track restart attempts, cooldowns,
or exponential backoff across invocations. Each cron run starts a fresh process
with no knowledge of what the previous run did. This skill documents the pattern
for persisting monitor state to prevent restart storms and ensure cooldowns
actually fire across cron boundaries.

## When to Use

- Building or auditing a cron-based service monitor that restarts failed services
- The monitor uses `--once` one-shot mode from cron (common pattern)
- The monitor claims cooldowns/backoff but the state tracking is in-memory only
- You suspect a service is being restarted too aggressively across cron invocations

## Trigger Conditions

A monitoring script exhibits one or more of these anti-patterns:

1. **Dead cooldown constant** — A `RESTART_COOLDOWN` or `COOLDOWN_SECONDS`
   constant is defined but never referenced in the restart logic
2. **Local restart-attempt tracking** — `restart_attempts = {}` is a local
   variable inside the check function, resetting every invocation
3. **No state file or shared store** — No Redis key, file, or DB table is used
   to persist restart timestamps between runs
4. **Per-invocation attempt limits only** — `MAX_RESTART_ATTEMPTS` limits
   attempts within a single run, not across cron cycles

## Pattern: State-Persistent Restart Tracking

### What Breaks

```python
# ❌ BROKEN: state is local, resets every cron invocation
RESTART_COOLDOWN = 600  # dead code — never used
MAX_RESTART_ATTEMPTS = 3

def check_and_restart_services():
    restart_attempts = {}  # ← resets on every cron run
    for service in SERVICES:
        if needs_restart(service):
            attempts = restart_attempts.get(service, 0)
            if attempts >= MAX_RESTART_ATTEMPTS:
                continue  # only limits per-run, not across runs
            restart_service(service)
            restart_attempts[service] = attempts + 1
```

### What Works

```python
# ✅ CORRECT: state persists across cron invocations via Redis
import redis, time, json

r = redis.Redis(host='localhost', port=6379, db=0)
COOLDOWN_KEY_PREFIX = "restart_cooldown:"

def check_and_restart_services():
    for service in SERVICES:
        if not needs_restart(service):
            continue

        # Check cooldown window
        cooldown_key = f"{COOLDOWN_KEY_PREFIX}{service}"
        last_restart = r.get(cooldown_key)
        if last_restart:
            elapsed = time.time() - float(last_restart)
            if elapsed < RESTART_COOLDOWN:
                log.info(f"{service}: in cooldown ({elapsed}s < {RESTART_COOLDOWN}s), skipping")
                continue

        # Check attempt history within the cooldown window
        history_key = f"restart_history:{service}"
        history = json.loads(r.get(history_key) or "[]")
        # Prune history older than cooldown window
        history = [t for t in history if time.time() - t < RESTART_COOLDOWN]

        if len(history) >= MAX_RESTART_ATTEMPTS:
            log.warning(f"{service}: exceeded {MAX_RESTART_ATTEMPTS} restarts in {RESTART_COOLDOWN}s window")
            continue

        # Attempt restart
        if restart_service(service):
            now = time.time()
            r.setex(cooldown_key, RESTART_COOLDOWN + 10, str(now))
            history.append(now)
            r.setex(history_key, RESTART_COOLDOWN + 10, json.dumps(history))
```

### File-Based Fallback (no Redis available)

```python
import json, os, time
from pathlib import Path

STATE_DIR = Path("/tmp/cron_monitor_state")
STATE_DIR.mkdir(exist_ok=True)

def load_state(service):
    path = STATE_DIR / f"{service.replace('.', '_').replace('@', '_')}.json"
    if path.exists():
        try:
            return json.loads(path.read_text())
        except (json.JSONDecodeError, OSError):
            pass
    return {"attempts": [], "last_restart": 0}

def save_state(service, state):
    path = STATE_DIR / f"{service.replace('.', '_').replace('@', '_')}.json"
    path.write_text(json.dumps(state))
```

## Case Study: enrichment-service-monitor (Sep 4, 2026)

### Problem

The `enrichment_service_monitor.py` script (v1.0.0) defines:

```python
RESTART_COOLDOWN = 600  # 10 minutes between restarts of same service
MAX_RESTART_ATTEMPTS = 3
```

But `RESTART_COOLDOWN` is **never referenced** in any function — it is dead code.
The `restart_attempts` dict is **local** to `check_and_restart_services()` and
resets to `{}` on every invocation. In cron `--once` mode, `MAX_RESTART_ATTEMPTS=3`
limits only within a single 5-minute run, not across cycles.

The companion `enrichment-service-monitor` SKILL.md (v1.0.0) claims "Applies
exponential backoff cooldown (10 min between restarts)" — this is **not true**
based on the actual code.

### Impact

A service that fails repeatedly across cron invocations (every 5 min) can be
restarted up to 3 times **per run** with no cooldown between runs. This can cause
restart storms, resource exhaustion, and D-Bus `Connection timed out` errors.

### Fix

1. Persist `restart_attempts` and last-restart timestamps to Redis or a local
   state file
2. Enforce `RESTART_COOLDOWN` between same-service restarts across cron cycles
3. Remove the dead `RESTART_COOLDOWN` constant from code or implement it for real
4. Correct the SKILL.md "exponential backoff" claim — the code has neither
   exponential backoff nor a functional cooldown

> The `enrichment-service-monitor` skill is **user-owned** (not curator-managed).
> Coordinate with Brian before modifying the script or its SKILL.md. Use
> `hermes curator adopt enrichment-service-monitor` to opt it in for autonomous edits.

### Verification

After fix, a service that fails repeatedly should show decreasing restart
frequency as the cooldown window fills up. Check:

```bash
# Redis-based state
KEYS "restart_cooldown:*"
KEYS "restart_history:*"
TTL "restart_cooldown:vera_enricher.service"

# File-based state
ls /tmp/cron_monitor_state/
cat /tmp/cron_monitor_state/vera_enricher_service.json
```

## Anti-Patterns

- **Assuming in-memory state survives cron invocations** — each `python3 … --once` is a fresh process
- **Defining constants without using them** — `RESTART_COOLDOWN = 600` that's never checked creates false documentation in SKILL.md
- **Trusting SKILL.md over code** — always verify cooldown logic against the actual script source, not the documentation
- **Local dict for attempt tracking in one-shot mode** — `restart_attempts = {}` inside a function called once per process is equivalent to no tracking at all
- **Per-run limits only** — limiting restarts to 3 per single invocation does nothing when the cron runs every 5 minutes

## Related Skills

- `transient-service-retry-patterns` — retrying individual systemctl commands within a single run
- `enrichment-monitor-patterns` — patterns observed during enrichment monitoring (includes `restart_service_missing_retry_logic` and `restart_cooldown_dead_code_and_non_persistent_attempts` patterns; references `restart-cooldown-dead-code-2026-09-04.md`)
- `enrichment-service-monitor-cron-usage` — how to run the enrichment monitor in cron one-shot mode (includes Sep 4 2026 run reports)
- `enrichment-service-monitor` — the specific monitor script (user-owned; coordinate with Brian before modifying)

## References

- Evidence: `enrichment-monitor-patterns/references/restart-cooldown-dead-code-2026-09-04.md`
- Runtime report: `enrichment-service-monitor-cron-usage/references/sep04-2306-monitor-run.md`