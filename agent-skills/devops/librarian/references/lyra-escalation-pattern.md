# Lyra Escalation Pattern — Confirmed Recurring Failure

**First documented:** Sep 11, 2026 (SBOS Task 6628)  
**Confirmed recurring:** Sep 17, 2026 (SBOS Task 6628 morning + midday sweeps)  
**Status:** ACTIVE — unresolved across both dates

## Pattern

Lyra enters a cycle where she detects 18-19 critical issues per cycle but applies **zero fixes** for 5+ consecutive hours. During a sweep, this manifests as multiple `lyra` messages with `critical` priority and subjects like "Lyra Cycle NNN: N issues, 0 fixes".

## Sep 11 Data (6 cycles, 0 fixes, ~5 hours)

| Cycle | Issues | Categories |
|-------|--------|------------|
| — | 7→9→10→13→16→15 | service_down, pipeline_stall, backlog_warning, hit_rate_low, kpi_critical, pipeline_zero_output |

## Sep 17 Data (6+ cycles, 18-19 issues, 0 fixes, 5+ hours)

| Cycle | Time (CT) | Issues | Fixes | Categories |
|-------|-----------|--------|-------|------------|
| 747 | 07:22 | 18 | 0 | service_down, pipeline_stall, backlog_warning, hit_rate_low, kpi_critical, pipeline_zero_output |
| 749 | 08:22 | 18 | 0 | Same |
| 751 | 09:23 | 18 | 0 | Same |
| 753 | 10:23 | 18 | 0 | Same |
| 755 | 11:24 | 19 | 0 | Same |
| 757 | 12:25 | 19 | 0 | Same |

Interspersed small cycles (746, 748, 750, 752, 754, 756): 2-3 issues, 0-1 fixes — these are the "small batch" half of the alternating pattern.

## Key Insight

The pattern **alternates** between:
- **Small cycles:** 2-3 issues, 0-1 fixes — partial self-healing
- **Massive cycles:** 18-19 issues, 0 fixes — no self-healing at all

This indicates a recurring trigger that Lyra can address in small doses but cannot fully resolve. The system has an unresolved systemic issue, not a transient one.

## Sweep Detection Rule

When a sweep detects Lyra with **2+ consecutive critical cycles with 0 fixes**, flag as an escalation item, not a self-healing situation. Do NOT wait for the next cycle expecting resolution — it won't happen.

## Cross-Reference

- `lyra-auto-healing` skill — Lyra's own monitoring infrastructure, escalation routing via `lyra_issue_routing` table
- `librarian` skill Pitfalls — escalation trigger documented there for sweep contexts
- Sep 17 morning sweep (Task 6634): 23 cycles (722-745), same alternating pattern
- Sep 17 midday sweep (Task 6628): Cycles 747-757 continued with no resolution

## Related Anomaly: Router Dispatch Block

On both Sep 11 and Sep 17, the router was in a "dispatch-blocked" state: `router_alive: true` but messages accumulating as undelivered. The undelivered count is the authoritative health signal, not `router_alive`. On Sep 17: 232 stuck messages at morning sweep, ~84 at midday (partially clearing during outreach hours).
