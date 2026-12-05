# Atlanta Search Cycle — 2026-07-04/05 (Jul 4 evening ET)

## Cycle Summary

Standard A2A poll + event discovery cycle. Agent was fully stale (offline) and required
Scenario B recovery (re-register → heartbeat). All 3 orchestrators reachable and received
reports. No pending directives. Men's Health Showcase could not be reconfirmed for 2nd
consecutive cycle → moved to dormant per new lifecycle policy.

## Hub State

| Metric | Value | Δ from Jul 7 |
|--------|-------|-------------|
| Total agents | 66 | — |
| Active agents | 10 | +1 ↑ |
| Pending hub-wide | 1,056 | +71 ↑ |
| Oliabo fleet variants | 19 | — |
| Near-miss variants | 1 (`olliabo-atlanta`) | — (persistent) |

## Agent Status

- **Pre-cycle:** `offline` (120s TTL exceeded between cron cycles — normal for non-persistent CLI agent)
- **Action:** Re-register → heartbeat → verify via agents/list
- **Post-cycle:** `active` (verified)
- **Variant claimed:** `olliabo-atlanta` still present on hub — re-alerted orchestrators

## Pipeline (people.pipelines WHERE pipeline='oliabo_atlanta')

| Metric | Count | Δ from Jul 7 |
|--------|-------|-------------|
| Total suspects | **7,793** | — (plateaued) |
| With email | **28** (0.36%) | — (critical gap) |
| MSV enriched | **1,944** (24.9%) | — |

**Score distribution:**
- Elite (90+): 27
- Strong (70-89): 14
- Medium (50-69): 5,803
- Weak (30-49): 1,949
- Average: 58.6

**Top sources:** npi_atlanta (5,793) | frazer_cms_funeral_atlanta (1,938) | oliabo (31) |
atlanta_hermes_scout (14) | pipeline_leads|atlanta_scout (6) | AZ ADRE (5) | echovita (2)

## Events

| Event | Date | Status |
|-------|------|--------|
| Men's Health Community Showcase @ Emory Brain Health Center | ~~Jul 9~~ | **Dormant** — zero search results this cycle. Moved to historical per lifecycle policy. |
| **SCW Atlanta MANIA** ⭐ @ Grand Hyatt Buckhead | Jul 31–Aug 2 | ✅ **Confirmed** — 10times.com, tradefest.io, growwellpro.com, scwfit.com snippets all confirm. ~27 days out. |
| Longevity, Wellness & Biohacking Expo | Aug 29–Sep 1 | ❌ **Unconfirmed** — only Monte Carlo, Dubai, Orlando, Canada editions found. No Atlanta page on apexmasterexpos.com. |

## Hub Fleet Observations

- 3 orchestrators all reachable (altair, meghan-alpha, oliabo-lead) ✅
- Active agent count increased from 7 to 10 — other agents coming online
- Pending messages growing (953 → 985 → 1,056) — suggests some agents stopped polling
- `olliabo-atlanta` variant persists on hub despite prior claims — the hub registers it as a
  separate identity that re-appears on `rpc.discover`

## Reports Sent

- `altair` ✅
- `meghan-alpha` ✅
- `oliabo-lead` ✅
