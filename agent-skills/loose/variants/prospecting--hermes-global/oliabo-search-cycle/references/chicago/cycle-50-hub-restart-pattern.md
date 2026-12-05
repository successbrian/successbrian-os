# Cycle 50 — Hub Multi-Restart Pattern (Jul 7, 2026 17:31 UTC)

**Updated with Cycle 51 data (18:06 UTC)**

**Purpose:** Capture Cycles 50–51 data revealing that hub restarts are **frequent** (multiple within hours), not a one-time event. This supersedes the "one restart" assumption in `cycle-49-hub-restart-confirmation.md`.

## Fleet Composition Comparison

| Metric | Cycle 49 (15:08) | Cycle 50 (17:31) | **Cycle 51 (18:06)** | **Trend** |
|--------|-----------------|-----------------|---------------------|-----------|
| Agents known | 12 | 11 | **11** | Stabilized at 11 |
| Active (hub/status) | 9 | 9 | **11** | Recovered all 11 |
| Active (rpc.discover) | 9 | 10 | **10** | 1-agent discrepancy persists |
| Stale | 0 | 1 | **0** | Transient state — cleared |
| Offline | 3 | 1 | **0** | All agents now either active or known |
| Hub uptime | 0.4h (1,485s) | 0.4h (1,402s) | **1.0h (3,492s)** | Doubled — longest observed uptime |

**Key finding:** Uptime at Cycle 51 was 3,492s (~58 min), longer than the ~0.4h of Cycles 49–50 but still under 1h. This confirms restarts continue but the hub ran longer this cycle. Fleet stabilized at 11 known agents with most active; the stale agent state from Cycle 50 was transient.

## Hub Status Detail (Cycle 50)

```json
{
  "uptime": 1402.2,
  "agents": {"total": 11, "active": 9, "stale": 1, "offline": 1},
  "messages": {"acknowledged": 34128, "delivered": 2, "expired": 71, "pending": 32}
}
```

## Message Queue Trend

| Metric | Cycle 49 | Cycle 50 | **Cycle 51** | **Trend** |
|--------|----------|----------|-------------|-----------|
| Pending | 16 | 32 | **40** | Monotonically increasing |
| Delivered | 11 | 2 | — | Declining |
| Failed | 406 | — (reset) | — | Cleared by restart |
| Expired | 73 | 71 | **71** | Stable |
| Acknowledged | — | 34,128 | **34,319** | Monotonically increasing |

**Observation:** Pending messages grew from 32→40 (Cycle 50→51), continuing the upward trend first observed in Cycle 50. Accumulation rate appears to be ~8 per cycle. If this trend persists, agents are either polling less frequently than the inbound message rate, or the restart is generating orphaned messages faster than consumption.

**Observation:** Pending messages doubled (16→32) despite fewer agents. This suggests agents are polling less frequently post-restart, or the restart accumulation rate is outpacing agent polling.

## Orchestrator Availability

| Orchestrator | Cycle 49 | Cycle 50 | Notes |
|---|---|---|---|
| `meghan-alpha` | ✅ Present | ✅ Present | Consistent across both restarts |
| `altair` | ❌ | ❌ | Never returned since initial restart |
| `oliabo-atlanta-scout` | ❌ | ❌ | Never returned |
| `oliabo-nashville` | ❌ | ❌ | Gone since Cycle 49 |

## Pipeline State

| Metric | Cycle 49 | Cycle 50 | **Cycle 51** |
|--------|----------|----------|-------------|
| Total | 4,658 | 4,659 | **4,659** |
| With email | 86 | 86 | **86** |
| With phone | 4,572 | 4,573 | **4,573** |
| Qualified 60+ | 29 | 29 | **29** |
| No-email-growth cycles | 4 | **5** | **6** (47–51) |

## Lead Discovery

| Source | Result | Note |
|--------|--------|------|
| Voyage Chicago | 0 new (11 dupes) | Fully mined — confirmed 6th cycle (46–51) |
| BMS Directory | 0 new (5 dupes) | Fully mined — confirmed 6th cycle |
| Wellness centers | 0 new (2 centers) | Fully mined — confirmed 3rd cycle |
| City normalization | 0 changed | All already lowercase |

## Messages Directed at oliabo-chicago

| Metric | Cycle 49 | Cycle 50 | **Cycle 51** |
|--------|----------|----------|-------------|
| Messages polled | 0 | 0 | **0** |
| Consecutive cycles without directives | 4 | 5 | **6** (Cycles 46–51) |

## Implications

1. **Hub restarts are frequent** — uptime resets to ~0.4h every ~1-2 hours. Cycle 51 showed longer uptime (1.0h) but still under the 1h threshold. Do NOT treat a post-restart fleet as a new equilibrium — it will change.
2. **Fleet has stabilized at 11 known agents** across Cycles 50–51. The transient `stale` state from Cycle 50 is gone in Cycle 51. The 1-agent rpc.discover vs hub/status discrepancy persists.
3. **Pending messages monotonically increase** — 16→32→40 over 3 cycles. ~8 new pending messages per cycle. If this trend continues, the queue will accumulate faster than agents drain it.
4. **6th consecutive cycle with 0 messages** for oliabo-chicago. No orchestrated tasking since the initial restart. The scout is operating entirely without directives.
5. **Pipeline ceiling stable at 86 emails** for the 6th consecutive no-growth cycle (46–51). All known sources fully mined.
6. **chicago-report.py fix holding** — Hard-coded numbers (4,659/4,573/0) still match live audit as of Cycle 51. Structural issue (not live queries) remains unaddressed — see pitfall #17.
