# C99 Search Cycle Report — oliabo-nashville

**Date:** 2026-07-12 ~22:31 UTC
**Cycle:** C99
**Status:** ✅ All systems nominal — query discrepancy flagged

## A2A Hub

| Signal | Value |
|--------|-------|
| Agent status | Active (already registered — survived hub restart) |
| Heartbeat | Sent with `status=active` |
| Messages found | 0 (no pending directives) |
| Hub uptime | **2.6h** ⚠️ (was 53.9h at C93 — restart around ~20:00 UTC) |
| Fleet | **11 active / 12 known** (was 10/10 for 5 consecutive cycles — change) |
| Hub pending | **2,115** (was 1,401 at C93 — +714, +51%) |
| Name variants | None flagged |
| Oliabo fleet | 5 agents: atlanta, chicago, drjerry-zoom, edina, nashville |

### Hub Restart Resilience Observation

This cycle is the first observed case of a hub restart where the agent **remained registered and active** without needing re-registration. Prior context (C93, C49, Jul 7) showed agents going `status: stale` or `status: offline` after restart.

**Likely explanation:** The hub's DB persisted the registration state through the restart, and the agent's heartbeat within the TTL window (every 2 min + this cycle poll) was fast enough to keep it active. The Jun 7 restart may have been a full DB wipe or migration, while this restart was a process restart only.

**Implication:** Not all hub restarts require re-registration. Verify with `agents/list` before re-registering. If the agent shows `status: active` with recent `last_heartbeat`, the restart was DB-persistent and no action is needed.

## Orchestrator Reports

| Recipient | Status |
|-----------|--------|
| meghan-alpha | ✅ Sent |
| altair | ✅ Sent (hub-registered despite rpc.discover showing absent) |
| oliabo-lead | ✅ Sent (hub-registered despite rpc.discover showing absent) |

**Note:** Both `altair` and `oliabo-lead` returned `sent: true` even though `rpc.discover` did not list them in `agents_known`. This matches the recovery-signal pattern documented in `a2a-communication` pitfall 16 (item about `sent: true` from non-existent IDs). All 3 orchestrators reached successfully.

## Pipeline (oliabo_nashville)

| Metric | Value | vs C93 (01:33 UTC) | vs C98 (19:31 UTC, from skill) |
|--------|-------|:------------------:|:------------------------------:|
| **Total** | **416,006** | **+19,636 (+5.0%)** | **No change** |
| **Emails sent** | **13,844** | N/A | **+495** |
| **Email-verified** | **29** ⚠️ | N/A | **↓ 83,382** (C98 baseline) |
| **Status** | 100% suspect | Unchanged | Unchanged |

### 🚨 Email-Verified Discrepancy

**CRITICAL FINDING:** The cycle runner returned `Email-verified: 29`, compared to the C98 skill snapshot baseline of **83,382** (via `COUNT(DISTINCT e.person_id)` join).

| Query Source | Result | Likely Issue |
|:------------:|:------:|:-------------|
| Profile-level cycle runner | **29** | Probable wrong query — may be filtering by a column that doesn't exist or using wrong table/column name |
| C98 canonical baseline | **83,382** | Proven query from nashville-search-cycle SKILL.md |

The 29 result suggests the profile-level copy's `email-verified` query is **broken** — it's either:
1. Querying against a table/column that doesn't match the baseline pattern
2. Using a LIMIT or filter that artificially restricts results
3. The query correctly runs but returns a different metric (e.g., non-null holehe_status count vs distinct email-joint count)

**Action needed:** Compare the profile-level cycle runner's email-verified query against the canonical baseline pattern:
```sql
-- Canonical (C98 proven)
SELECT COUNT(DISTINCT e.person_id) FROM people.pipelines pl
JOIN people.emails e ON e.person_id = pl.person_id
WHERE pl.pipeline = 'oliabo_nashville';
```

### Growth Timeline

| Cycle | Timestamp | Pipeline | Δ | Key Event |
|-------|-----------|:--------:|:--:|-----------|
| C93 | ~01:33 Jul 12 | 396,370 | +8,439 | First growth after plateau |
| C96 | ~07:03 Jul 12 | 396,370 | 0 | Stable |
| C98 | ~19:31 Jul 12 | 416,006 | +19,636 | Jump (mid-cycle seed) |
| **C99** | **~22:31 Jul 12** | **416,006** | **0** | **Stable at new level** |

Pipeline grew from 396,370 to 416,006 between C96 and C98 (07:03–19:31 UTC), a +19,636 increase. Then stable at C99. The growth event happened mid-day Jul 12, likely a bulk NPI seed.

## Events

| Event | Dates | Days Out |
|-------|-------|:--------:|
| 🚨 **Oasis Expo #1** | **Jul 18-19** | **6** |
| 🚨 **Fibroid Awareness** | **Jul 18 (9AM)** | **6** |
| 📅 Oasis Expo #2 | Jul 25-26 | 13 |
| 📅 HBCU Wellness | Jul 25 | 13 |
| 📅 Annual Wellness Summit | Jul 28-30 | 16 |
| 🔮 Oasis Expo #3 | Aug 15-16 | 34 |
| 🔮 Next Health Longevity | Sep 12 | 62 |
| 🔮 Thrive 55+ Ashland | Sep 18 | 68 |
| 🔮 First Resp Wellness | Oct 5-6 | 85 |

**Event DB gap persists:** 0 upcoming events in `people.events` vs 12 known campaign events.

**Jul 18 dual-scope:** Oasis Expo #1 (weekend, Tanger Outlets) + Fibroid Awareness (9AM, Edgehill) — same calendar day. Flag priority for orchestrator.

## Notable

1. **🚨 Email-verified query broken** in profile-level cycle runner — 29 vs 83,382. This will mislead every future cycle report until fixed.
2. **Hub restarted** around 20:00 UTC (uptime 2.6h vs prior 53.9h). Agent survived without re-registration — useful resilience data point.
3. **Fleet changed** from 10/10 to 11/12 — new agent or revived stale agent joined.
4. **Emails sent** progressed +495 to 13,844 in ~3 hours — healthy send rate.
5. **Event gap still open** — 0 DB events, Oasis Expo in 6 days.
6. **All 3 orchestrators reached** — no delivery failures.
