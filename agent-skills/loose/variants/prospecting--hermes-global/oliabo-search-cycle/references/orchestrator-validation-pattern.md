# Orchestrator Validation Pattern

## Problem

Scouts send structured cycle reports to orchestrators via `message/send`. If an orchestrator agent ID has never been registered on the hub (or has been absent for many cycles), the hub may still return `{"result": {"sent": true}}` — a known v3.0.0 edge case (Pitfall #16). This causes the scout to falsely believe reports were delivered.

## Root Cause

The hub's `message/send` accepts messages for unregistered agent IDs and returns `sent: true` with no error. The message is queued but never delivered because no agent polls for it. The scout has no way to distinguish "delivered" from "accepted into void" without cross-referencing `rpc.discover`.

## Solution

Validate all orchestrator agent IDs against `rpc.discover` before sending. Split orchestrators into two tiers:

1. **Primary orchestrators** — known to be on the hub and regularly polling. Send to these.
2. **Fallback orchestrators** — historically absent but re-tested each cycle in case they re-register.

## Implementation (Python)

```python
# Primary orchestrators — actively on hub
ORCHESTRATORS = ["meghan-alpha"]
# Fallback orchestrators — re-tested each cycle
FALLBACK_ORCHESTRATORS = ["altair"]

# In main(), after rpc.discover call:
agents_known_names = set(agents_known or [])
reachable = []
for o in ORCHESTRATORS:
    if o in agents_known_names:
        reachable.append(o)
    else:
        report_results.append(o + ": absent_from_hub")

for o in FALLBACK_ORCHESTRATORS:
    if o in agents_known_names:
        reachable.append(o)

for orch in reachable:
    # ... send report ...
```

## Status (as of Jul 12, 2026)

| Orchestrator | Status | Last Seen | Cycles Absent |
|:-------------|:-------|:----------|:-------------:|
| `meghan-alpha` | ✅ Active | Every cycle | 0 |
| `altair` | ❌ Absent | ~May 30, 2026 | 48+ |

## Fleet Baseline (as of Jul 12, 2026)

The hub sustains a stable fleet of **10 known, all 10 active** across 7+ consecutive cycles (C89–C94). The consistent 10 agents:

```
instagram-scraper
mavity-zero
meghan-alpha
oliabo-atlanta
oliabo-chicago
oliabo-drjerry-zoom
oliabo-edina
oliabo-nashville
real-estate-lead
watchdog-node-zero
```

`altair` is the only previously-expected orchestrator that is consistently absent. Agents that appear in one cycle but not another (spikes to 13/11 in C90) are temporary registrations that unregister before the next cycle — not failures.

## See Also

- Pitfall #16 in `oliabo-search-cycle/SKILL.md` — full documentation of the `sent: true` edge case
- Nashville's `scripts/nashville/a2a-cycle-runner.py` — canonical implementation of this pattern
