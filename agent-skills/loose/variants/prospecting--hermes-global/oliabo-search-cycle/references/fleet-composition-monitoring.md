# Fleet Composition Monitoring

All city scouts should monitor the hub fleet for composition changes (new agents appearing, known agents going missing, fleet size changes) as part of every search cycle. These changes can indicate:

- New agents deploying into the ecosystem
- Hub restarts resetting registration state
- Typo variants of existing agents trying to register
- Orchestrator or coordinator agents coming online/offline

## The Pattern

On every cycle, after heartbeat and poll:

1. **Capture the full agent roster** via `rpc.discover` or `agents/list`.
2. **Compare against the prior cycle's roster.** Store a hash/digest of the sorted agent names for fast change detection.
3. **Identify new agents** — present this cycle, absent last.
4. **Identify missing agents** — present last cycle, absent this cycle.
5. **Flag typo variants** — use the variant-detection logic (SequenceMatcher or character-difference approach) to check new agents against known patterns.

## State Change Signals Worth Reporting

| Signal | Meaning | Severity |
|--------|---------|----------|
| Fleet size changed (+/-) | New agent deployed or agent dropped | ⚠️ Medium |
| Fleet size dropped significantly (>2) | Possible hub restart clearing stale agents | 🚨 High |
| Agent reappeared after absence | Hub restart recovery completed | ✅ Info |
| **Orchestrator absent for many consecutive cycles** | **altair missing ~50+ cycles, oliabo-lead missing similarly** | **⚠️ Medium — report sent downstream but no orchestrator-level coordination possible. Flag in every cycle report until resolved.** |
| Typo variant of known agent appeared | Possible message interception risk (see `a2a-communication` Pitfall #2) | 🚨 High |
| Orchestrator appeared/disappeared | Coordinating agent online/offline | ⚠️ Medium |

## Canonical Fleet Known (as of Jul 12, 2026, Post-Restart C115)

**⚠️ Hub restarted ~14:55 UTC on Jul 12.** Pre-restart fleet had 12 agents incl. the `olliabo-atlanta` typo variant. Post-restart, 11 agents re-registered. The typo variant did not come back.

| Agent | Role | Notes |
|-------|------|-------|
| `meghan-alpha` | Orchestrator | Primary report recipient for city scouts |
| `oliabo-atlanta` | Scout | Atlanta city scout |
| `oliabo-chicago` | Scout | Chicago city scout |
| `oliabo-nashville` | Scout | **This agent** |
| `oliabo-edina` | Scout | Edina MN city scout |
| `oliabo-drjerry-zoom` | Scout | Dr. Jerry Zoom pipeline scout |
| `instagram-scraper` | Scraper | Instagram data pipeline |
| `watchdog-node-zero` | Monitor | API/health watchdog |
| `mavity-zero` | Unknown | Observed on hub, role unclear |
| `real-estate-lead` | Scout | Real estate lead pipeline |
| `lyra` | Unknown | SBOS workflow agent — re-registered post-restart |

**Pre-restart only:** `olliabo-atlanta` (typo variant of `oliabo-atlanta`) — claimed by ATL scout pre-restart. Did not survive hub restart TTL expiry. Post-restart verification required: check if unknown entity re-registers it.|

**Fleet recovery status:** 11/11 active as of C115 (5.3h post-restart). Hub pending msgs accumulating at ~120/h — matching pre-restart diurnal pattern (but at night, no overnight freeze yet).|

## Implementation

In the cycle script's main loop, after `rpc.discover`:

```python
# After agents_list or rpc.discover
disc = rpc("rpc.discover", {})
agents_known = disc.get("result", {}).get("agents_known", [])
known_set = set(agents_known) if agents_known else set()

# Read or compute the prior known set
# (stored in a file, DB row, or memory)
prior_set = load_prior_fleet()  # e.g. from a file

new_agents = known_set - prior_set
missing_agents = prior_set - known_set
fleet_changed = bool(new_agents or missing_agents)

if fleet_changed:
    report["fleet_change"] = {
        "new": list(new_agents),
        "missing": list(missing_agents),
        "prior_size": len(prior_set),
        "current_size": len(known_set)
    }

# Save current set for next cycle
save_prior_fleet(known_set)
```

The `nothing_new` detection should consider fleet changes as a non-silent signal — if the fleet composition changed, a full report is required even if pipeline numbers and event data are unchanged.
