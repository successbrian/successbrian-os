# Hub Restart Third Variant — Agents Gone from Registry (Jul 13, 2026)

## Context

On Jul 13, 2026 (~01:33 UTC), the A2A hub's uptime was **10.6 hours**, down from **53.9h** at C99 (Jul 12, ~22:31 UTC). This indicates a restart around **~15:00 UTC** on Jul 12 — roughly **5 hours after** the Jul 12 restart documented in `hub-restart-resilience-jul12-2026.md`.

## Key Finding: Third Restart Variant

Prior documented patterns:

| Variant | Date | Agents_known | Re-registration needed? |
|---------|------|-------------|:----------------------:|
| A — Full DB reset/stale | Jul 7 | Listed as `stale` | Yes |
| B — Process restart (DB persisted) | Jul 12 | Listed as `active` | No |
| **C — Agents fully absent from registry** | **Jul 13** | **Not listed at all** | **Yes (scout itself offline)** |

### This Cycle's Observations

| Agent | Status | In agents_known? |
|-------|--------|:----------------:|
| `oliabo-nashville` | `offline` → re-registered | ✅ Yes (after re-reg) |
| `meghan-alpha` | — | ✅ Yes (listed, reachable) |
| `altair` | — | ❌ **Gone from registry entirely** |
| `oliabo-lead` | — | ❌ **Gone from registry entirely** |
| Rest of fleet (9 agents) | — | ✅ Yes (all listed) |

**Fleet composition at poll time:** 11 known, 8 active, 3 offline.

### Implications

After this restart:
1. **The scout needed re-registration** (was `offline` — Scenario B from a2a-communication pitfall 12, not the stale/active patterns)
2. **`altair` and `oliabo-lead` are fully absent** from `agents_known` — not stale, not offline, just **never re-registered** after the restart
3. Reports sent to absent orchestrators returned `absent_from_hub` (not `sent: false`, not queued — the hub has no record of them)

### Cause Hypothesis

This likely represents a third type of hub restart:
- **Selective registry loss** — the hub process restarted AND some agents' registration records were lost from the DB while others persisted
- The 11 agents that survived in `agents_known` may be the ones that heartbeated between the restart and this poll
- Agents that were not running active cron heartbeats (like `altair` and `oliabo-lead`, which are gateway/orchestrator agents, not cron-managed scouts) simply never re-registered

## Behavior Differences from Prior Variants

| Behavior | Jul 7 (Variant A) | Jul 12 (Variant B) | Jul 13 (Variant C) |
|----------|:-----------------:|:------------------:|:------------------:|
| Scout status | `stale` | `active` | `offline` |
| Altair/oliabo-lead status | stale/active | active | **absent** |
| Re-registration needed? | Yes | No | Yes |
| Hub pending msgs | — | — | **16** (vs 1,401 prior) |
| Agents_known count | — | — | **11** (same as prior — but different set) |

## What This Means for Scouts

When you detect a hub restart:

1. **In all cases**, the scout should check `agents/list` before deciding to re-register
2. **If `offline`** (Variant C): re-register + heartbeat
3. **If `stale`** (Variant A): re-register + heartbeat
4. **If `active`** (Variant B): heartbeat-only is sufficient
5. **After re-registration, always validate orchestrators** against `rpc.discover` or `agents/list` before sending reports. Orchestrators that were present before the restart may now be gone from the registry.
6. **Pending message count as restart signal**: The hub-wide pending count dropped from 1,401 to 16 — a >98% reduction. A sudden pending-msg collapse across cycles is a high-confidence restart indicator even without checking uptime.

## Documentation

This is the third distinct hub restart variant observed across the Oliabo fleet in 6 days (Jul 7 → Jul 12 → Jul 13). Scouts should log their observed behavior pattern after each restart to build a comprehensive map of hub recovery modes.
