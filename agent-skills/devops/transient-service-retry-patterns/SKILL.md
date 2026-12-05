---
name: transient-service-retry-patterns
description: "Retry systemctl stop/start with backoff on 1st failure."
version: 1.0.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.

# Transient Service Retry Patterns

## Observation (2026-09-04)

During automated enrichment service restarts via `enrichment-service-monitor`, `systemctl stop <service>` and `systemctl start <service>` returned **"Connection timed out"** on the first attempt for multiple services (`vera_enricher.service`, `msv-firefox@5-8.service`). The services were healthy — the systemd manager socket was momentarily unavailable due to concurrent operations and load.

## Pattern

- **Symptom**: `systemctl stop/start` returns "Connection timed out"
- **Root cause**: systemd manager socket temporarily unavailable (heavy load, concurrent restarts)
- **Service status**: Often healthy — command just couldn't reach systemd at that moment
- **Failure mode without retry**: Service marked as "needs restart" → restart attempt fails → count incremented → potential false escalation to Brian

## Fix: Exponential Backoff Retry

Always wrap systemctl commands in a retry loop with 3 attempts and increasing delays:

```python
def _run_systemctl_with_retry(cmd, max_attempts=3, base_delay=5):
    """Run a systemctl command with exponential backoff retry."""
    for attempt in range(1, max_attempts + 1):
        success, stdout, stderr = run_command(cmd)
        if success:
            return success, stdout, stderr
        logger.warning(f"Attempt {attempt}/{max_attempts} failed for: {cmd}: {stderr}")
        if attempt < max_attempts:
            delay = base_delay * (2 ** (attempt - 1))
            logger.info(f"Retrying in {delay}s...")
            time.sleep(delay)
    return False, "", "Max retry attempts exceeded"
```

Apply to both stop and start:

```python
# Stop the service with retry
success, stdout, stderr = _run_systemctl_with_retry(f"systemctl stop {service_name}")
if not success:
    logger.error(f"Failed to stop {service_name} after {3} attempts: {stderr}")
    return False
time.sleep(5)
# Start the service with retry
success, stdout, stderr = _run_systemctl_with_retry(f"systemctl start {service_name}")
if not success:
    logger.error(f"Failed to start {service_name} after {3} attempts: {stderr}")
    return False
```

## Escalation Criteria

Escalate to Brian **only if all 3 attempts fail**. Single or double failures are expected transient behavior and must NOT trigger escalation. This prevents alert fatigue from false-positive "service down" reports.

## Deterministic restart failures — retry will NOT help

Some `systemctl start` failures are NOT transient (polkit "Interactive authentication
required" = no sudo; "unix socket is in use" = orphan process holding the port; ghost
service names = `systemctl cat` returns "No files found"). Retrying every cycle just spams
`[WARN] Failed to restart X`. Triage the failure mode before adding retries — full triage:
`references/deterministic-restart-failures.md`.

## When to Apply

This pattern applies to any service monitoring script that performs `systemctl stop/start` as part of a restart workflow. Especially relevant for enrichment service monitors, cron-based gateway restarts, and any automated systemd service management.

### Gap: enrichment_service_monitor.py does NOT use retry

The `enrichment_service_monitor.py` script (user-owned skill) contains a `restart_service()`
function that calls `systemctl restart`/`stop`/`start` directly via `run_command()` —
**it does not wrap these calls in `_run_systemctl_with_retry()`**.

This means the D-Bus "Connection timed out" failures that triggered this skill's creation
(vera_enricher at 09:07, msv-firefox@5-8 at 09:22) **will recur** on the first attempt
because the script never retries.

The script's two-branch `restart_service()` structure:
- **Inactive service** → `reset-failed + start` ✅ (avoids the stop-hang; no retry needed since reset-failed/start rarely timeout)
- **Active service** → `systemctl restart` → fallback `stop + reset-failed + start` ⚠️ (fallback `stop` has NO retry)

**Recommendation**: Patch `restart_service()` in `enrichment_service_monitor.py` to use
`_run_systemctl_with_retry()` for all systemctl operations, especially in the active-service
fallback path. Script lives in a **user-owned** skill directory — coordinate with Brian before modifying.

## Related Patterns

- See `fix-registry` entry for "Systemd Service Dead" for the baseline detection logic preceding retry
- Shares the `SILENT_FIX` type with other transient infrastructure fixes (PG connections, disk pressure, cron staleness with data present)
- Integrates with `enrichment-service-monitor` skill's `restart_service()` function — but note the gap above: the script does **not** currently implement this retry pattern
- See `enrichment-monitor-patterns` → `restart_service_missing_retry_logic` and `msv_firefox_scope_gap` patterns

## Resolution Tracking

After successful retry-and-restart verification, call `resolve_alert()` from `/home/successbrian/scripts/alert_resolution.py` to mark the original alert as resolved in the knowledge_bridge/agent_dreams/question_engine channels, preventing alert accumulation and fatigue.