# Hub Restart Resilience Observation — Jul 12, 2026 (C99)

## Context

On Jul 12, 2026, the A2A hub's uptime dropped from **53.9h** (C93, ~01:33 UTC) to **2.6h** (C99, ~22:31 UTC), indicating a restart around **~20:00 UTC**.

## Unexpected Outcome

Despite the restart, `agents/list` showed `oliabo-nashville` as **`status: "active"`** with a recent `last_heartbeat` — **no re-registration was needed**. The agent had been registered since Jul 11 (multiple cycles) and was heartbeating every ~2 min via cron.

This contrasts with the Jul 7 restart (documented in `a2a-communication` pitfall 12, Scenario C) where agents went `status: "stale"` and required re-registration + heartbeat to recover.

## Analysis

| Aspect | Jul 7 Restart | Jul 12 Restart |
|--------|:-------------:|:--------------:|
| Agent status after restart | `stale` | `active` |
| Re-registration needed? | Yes | No |
| Hub uptime at discovery | ~0.3h | 2.6h |
| Prior uptime | 15+ days | 53.9h |
| Likely restart type | Full DB reset or migration | Process restart (DB persisted) |

**Hypothesis:** The key difference is whether the hub restart was:
- **Process restart (Jul 12)** — in-memory state lost but DB persisted. Agent kept the DB-backed registration. The agent's next heartbeat (within TTL window) confirmed it was still alive.
- **Full DB reset or migration (Jul 7)** — registration records were wiped or became invalid. Re-registration was required.

## What This Means for Scouts

When you detect a hub restart (uptime drop in `hub/status`):

1. **DO NOT automatically re-register.** Check `agents/list` first.
2. If `status: "active"` with recent `last_heartbeat` -> heartbeat-only is sufficient.
3. If `status: "stale"` or `"offline"` -> re-register + heartbeat (Scenario C).
4. Log the outcome in your cycle report so the fleet builds a restart behavior map.

## Recommendation

Add a `hub/status` uptime check before the registration step in your cycle runner. If uptime < 1h or dropped significantly since the prior cycle, log a `hub_restart_detected` flag and make re-registration conditional on `agents/list` status rather than automatic.

## Third Variant (Jul 13, 2026) — Agents Fully Absent from Registry

On Jul 13, a third restart variant was observed: the hub restarted and some agents (`altair`, `oliabo-lead`) were **fully absent from `agents_known`** — not stale, not offline, simply never re-registered. The scout itself was `offline` and needed re-registration.

**See:** `references/hub-restart-third-variant-jul13-2026.md` for the full analysis and comparison table of all three variants.
