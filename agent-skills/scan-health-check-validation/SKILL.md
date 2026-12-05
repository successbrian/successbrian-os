---
name: scan-health-check-validation
description: Detect health checks that miss hidden degraded states.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Scan Health Check Validation

## When to Use
Use when scanning or monitoring systems check external service health and may miss degraded states that return valid responses with empty/critical data missing. Apply when the health check logic only validates HTTP status or error strings but not the semantic content of the response.

## Trigger Conditions
- A health check/sub-scan returns exit code 0 and valid JSON
- The response contains data that indicates a problem (e.g., empty agents list, zero count, None values)
- The check only looks for: HTTP error strings, non-zero exit codes, or specific error keywords
- A previous scan session found a pending issue that the health check should have caught

## Common Detection Gaps
1. **Empty response blind spot** — JSON parses successfully, return code is 0, but key fields are empty/missing (e.g., `{"agents":{}}`, count=0, `null`)
2. **Semantic vs syntactic validation** — checking for "error" in text but not validating the data structure's meaning
3. **External vs internal endpoint mismatch** — health check targets a different URL/port than the actual service (e.g., external IP vs localhost)
4. **Response field absence** — checking for key presence but not key population (e.g., `agents` key exists but is empty dict)
5. **Cron context limitations** — scripts that work interactively but fail in cron due to path, env, or connectivity differences
6. **Service appears up but systemd is dead** — an agent or service reports `router_alive: true` or healthy status while its systemd unit is **inactive** (Sep 19 2026: both `telegram-router` and `hermes-cron` were systemd-inactive while outbox agents reported healthy). The status check validates the process, not the service supervisor. Always cross-check systemd status with `systemctl is-active <service>` when a sweep finds unexpected undelivered messages.

## Recommended Pattern
```python
# Check both transport AND semantic health
result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
if result.returncode != 0:
    return "unhealthy_transport"
try:
    data = json.loads(result.stdout)
except json.JSONDecodeError:
    return "unhealthy_malformed_json"

# CRITICAL: Validate the data structure, not just its validity
agents = data.get("result", {}).get("agents", {})
if not agents:  # Empty dict or missing
    return "unhealthy_empty_agents"

return "healthy"
```

## Example: A2A Hub Health (from huddle_management.py scan)
The scan's A2A check needs the above pattern added:
1. Parse JSON response
2. Check `data["result"]["agents"]` is non-empty
3. Fall through to upgrade potential if either transport or semantic check fails

## Key Lesson (Sep 18 2026)
A2A hub returned `{"jsonrpc":"2.0","result":{"agents":{}},"id":1}` — valid JSON, zero agents.
Scan found "0 upgrade potentials" (missed it). Pending request "A2A hub unhealthy" from Sep 16 remained unresolved.
The gap: check looked for `returncode != 0 or "error" in stdout`, but hub had neither.
