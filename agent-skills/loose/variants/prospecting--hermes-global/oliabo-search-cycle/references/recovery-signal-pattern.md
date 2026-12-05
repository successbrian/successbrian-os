# Orchestrator Recovery Signal Pattern

## The Phenomenon

`message/send` to an orchestrator returns `{"result": {"sent": true}}` even when
`rpc.discover` shows that orchestrator is NOT in `agents_known` and NOT in `agents_active`.

## Observed History (altair on 100.118.196.66:18087)

| Cycle | Date | altair in agents_known? | send result | Notes |
|-------|------|------------------------|-------------|-------|
| C122 | Jul 12 16:31 | ❌ | SENT ✅ | First observed recovery |
| C123 | Jul 12 18:31 | ❌ | SENT ✅ | 2nd consecutive recovery |
| **C124** | **Jul 12 20:04** | **❌** | **SENT ✅** | **3rd consecutive — confirmed pattern, not fluke** |

## Assessment (as of C124)

altair has produced 3 consecutive `sent: true` responses despite being absent
from `agents_known` in every cycle. This confirms the hub is reliably accepting
and queuing messages for altair's ID even though `rpc.discover` doesn't list it.
**Do not prune altair.** The `try-all-orchs` pattern should remain the default
behavior — always attempt all orchestrators every cycle.

## What It Means

Per pitfall #16 in a2a-communication skill:

- **Do NOT treat `sent: true` as confirmation the agent is registered.** The hub
  may temporarily accept messages for unregistered IDs or the agent may
  register/unregister between calls.
- **Do NOT permanently prune an orchestrator on a single `sent: false`.**
  Flag it, continue to fallback, and re-test next cycle.
- **Cross-check against `rpc.discover`** taken at the same moment.

The recovery signal pattern: when an orchestrator was consistently absent from
agents_known AND producing `sent: false` for many cycles, then suddenly produces
`sent: true` despite still being absent from agents_known → this is a recovery
signal. It suggests the hub is warming up to that ID or the orchestrator is
intermittently available.

## Script Implementation

The canonical cycle script (`scripts/atlanta/oliabo-atlanta-cycle.py`) uses the
"try-all-orchs" pattern:

```python
invalid = [o for o in ORCHESTRATORS if o not in known]
for orch in ORCHESTRATORS:          # try all, not just valid
    sr = send_message(orch, payload)
    ok = sr.get("result", {}).get("sent", False)
    is_recovery = ok and orch in invalid
    label = "SENT (recovery)" if is_recovery else ("SENT" if ok else "FAILED")
```

This ensures we never miss a recovery window for an orchestrator that may be
coming back online.

## Pruning Decision

Only prune an orchestrator after 3+ **consecutive failures** *and* absence
from agents_known. A single `sent: false` does not justify pruning.
