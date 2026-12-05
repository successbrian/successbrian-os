# Atlanta Search Cycle — 2026-07-05 (04:03 UTC)

## Cycle Summary

Standard A2A poll cycle. Agent was already `active` (Scenario A — no stale-agent recovery needed). All 3 orchestrators reachable. Zero pending directives. SCW MANIA re-confirmed via secondary source (scwfit.com/atlanta/discounts/). Men's Health Showcase confirmed dormant for 3rd consecutive cycle.

## Hub State

| Metric | Value | Δ from Jul 7 |
|--------|-------|-------------|
| Total agents | 66 | — |
| Active agents | **6** | ↓ -3 |
| Pending hub-wide | **750** | ↓ -235 (↓23.9%) |
| Oliabo fleet variants | 19 | — |
| Near-miss variants | 1 (`olliabo-atlanta`) | Persistent (no new ones) |

## Agent Status

- **Pre-cycle:** `active` (first time staying active between cycles — heartbeat TTL maintained)
- **Action:** Heartbeat only (no re-registration needed)
- **Post-cycle:** `active` (verified via agents/list)
- **Heartbeat error:** Spurious -32004 (expected)
- **Variant claimed:** `olliabo-atlanta` still present on hub — re-alerted orchestrators via name_variant_alert

## Pipeline (people.pipelines WHERE pipeline='oliabo_atlanta')

| Metric | Count | Δ from Jul 7 |
|--------|-------|-------------|
| Total suspects | **7,793** | — (plateaued) |
| With email | **28** (0.36%) | — (critical gap) |
| MSV enriched | **1,944** (24.9%) | — |
| Average score | 58.6 | — |

**Score distribution:**
- Elite (90+): 27
- Strong (70-89): 14
- Medium (50-69): 5,803
- Weak (30-49): 1,949

**Top sources:** npi_atlanta (5,793) | frazer_cms_funeral_atlanta (1,938) | oliabo (31) | atlanta_hermes_scout (14) | pipeline_leads|atlanta_scout (6)

**Prospects (status='prospect'):** 0 — all still `suspect`.

## Events

| Event | Date | Status | Notes |
|-------|------|--------|-------|
| Men's Health Community Showcase @ Emory Brain Health Center | ~~Jul 9~~ | **Dormant** — 3rd consecutive cycle with zero results. Lifecycle policy: confirmed dormant. | |
| **SCW Atlanta MANIA** ⭐ @ Grand Hyatt Buckhead | Jul 31–Aug 2 | ✅ **Confirmed** — scwfit.com/atlanta/ snippet: *"July 31 – August 2, 2026. Grand Hyatt Atlanta Buckhead."* scwfit.com/atlanta/discounts/ confirms same dates. aihba.com cross-reference also matches. 26 days out. | |
| Longevity, Wellness & Biohacking Expo | Aug 29–Sep 1 (claimed) | ❌ **Unconfirmed** — only Monte Carlo (Dec 2026), Dubai (Nov 2026), Orlando (Oct–Nov 2026) editions found. No Atlanta page. | |

## Fleet Observations

- **Correlated drop:** Active agents dropped from 9→6 while pending_msgs dropped from 985→750. Pattern suggests agents going offline without clearing queues (pending held by non-polling agents).
- **First Scenario A cycle** — agent stayed `active` between cycles without going stale. Previously was always `offline` due to TTL expiration between cron runs. This may mean TTL was extended or the cycle gap was shorter.
- **3 orchestrators all reachable** (altair, meghan-alpha, oliabo-lead) ✅
- **No new near-miss variants** — the set is stable at 19 Oliabo-related, 1 near-miss (`olliabo-atlanta`).

## Reports Sent

- `altair` ✅
- `meghan-alpha` ✅
- `oliabo-lead` ✅
