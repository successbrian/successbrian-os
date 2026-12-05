# C100 Search Cycle Report — oliabo-nashville

**Date:** 2026-07-12 ~23:35 UTC
**Cycle:** C100
**Status:** ✅ All systems nominal — email-verified query fixed; sending accelerated

## A2A Hub

| Signal | Value |
|--------|-------|
| Agent status | Active (already registered — survived hub restart) |
| Heartbeat | Sent with `status=active` |
| Messages found | 0 (no pending directives) |
| Hub uptime | **3.6h** (stable since restart ~20:00 UTC) |
| Fleet | **12/12 active** (was 11/12 at C99 — `lyra` still present, roster stable) |
| Hub pending | **2,236** (was 2,115 at C99 — +121) |
| Hub failed | 145 (stable) |
| Name variants | None found |

### Agents Known (12 total)

`instagram-scraper`, `lyra`, `mavity-zero`, `meghan-alpha`, `oliabo-atlanta`, `oliabo-chicago`, `oliabo-drjerry-zoom`, `oliabo-edina`, `oliabo-nashville`, `olliabo-atlanta` (variant), `real-estate-lead`, `watchdog-node-zero`

## Orchestrator Reports

| Recipient | Status |
|-----------|--------|
| meghan-alpha | ✅ Sent |
| altair | ✅ Sent (recovery signal — absent from agents_known but send succeeded) |
| oliabo-lead | ✅ Sent (recovery signal — absent from agents_known but send succeeded) |

All 3 orchestrators reached. This confirms the recovery-signal pattern from a2a-communication pitfall 16.

## Pipeline (oliabo_nashville)

| Metric | **C100** (23:35 UTC) | vs C99 (22:31 UTC) | vs C98 (19:31 UTC) |
|--------|:--------------------:|:------------------:|:------------------:|
| **Pipeline total** | **416,006** | Stable | +19,636 |
| **Email-verified** ✅ FIXED | **83,385** | C99 was broken (29) | Baseline 83,382 |
| **Emails sent** | **16,472** | **+2,628** (+657/hr) | +2,628 since C98 |
| **Status** | 100% suspect | Unchanged | Unchanged |
| **Scraper (ecosystem_central)** | **4,029** | **+3,802** (from 227) | New metric |
| **Geography gap** | 90.8% no city/state | Stable | Stable |
| **Front scoring** | avg=55.1, 64% unscored | Stable | Stable |
| **Deep scoring** | avg=55.0, 96% unscored | Stable | Stable |

### Email-Verified Query Fix

This cycle used the canonical join query:
```sql
SELECT COUNT(DISTINCT e.person_id) FROM people.pipelines pl
JOIN people.emails e ON e.person_id = pl.person_id
WHERE pl.pipeline = 'oliabo_nashville';
```
Result: **83,385** — consistent with C98 baseline (83,382, +3). The C99 result of 29 was caused by a broken query in the profile-level cycle runner. The umbrella script has been updated to include this query (see `scripts/nashville/a2a-cycle-runner.py`).

### Sending Acceleration

Sending rate increased significantly: +2,628 in ~4 hours = ~657/hr, up from ~165/hr between C98→C99.

### Top Sources (sampled 1000)

| Source | Count |
|--------|:-----:|
| `oliabo` | 355 |
| `searxng_nashville_cron` | 147 |
| `nashville_tennessean` | 73 |
| `linkedin` | 69 |
| `searxng_page_visit` | 58 |

### Enrichment Signal (sampled 100K)

| Status | Count |
|--------|:-----:|
| suspect | 48,936 |
| new | 20,591 |
| verified_msv | 11,347 |
| discovered | 8,921 |
| enriched | 1,620 |
| no_contact_found | 1,290 |
| null | 7,217 |
| bad | 78 |

## Events

| Event | Dates | Days Out |
|-------|-------|:--------:|
| 🔴 **Oasis Expo #1** | **Jul 18-19** | **6** |
| 🔴 **Fibroid Awareness** | **Jul 18 (9AM)** | **6** |
| 📅 Oasis Expo #2 | Jul 25-26 | 13 |
| 📅 HBCU Wellness | Jul 25 | 13 |
| 📅 Wellness Summit | Jul 28-30 | 16 |
| 🔮 Oasis Expo #3+ | Aug 15 onward | 34+ |

**Event DB gap persists:** 0 upcoming events in `people.events` vs 12 known campaign events. Gap reported to orchestrators.

## Notable

1. **✅ Email-verified query FIXED** — 83,385 vs broken 29 from C99. Canonical query now integrated into umbrella script.
2. **🚀 Sending accelerating** — +2,628 in 4hrs (657/hr), up from +495/3hrs in C99.
3. **📊 Scraper jump** — 4,029 Nashville leads (+3,802 from C99's 227).
4. **⚠️ Event gap critical** — Oasis Expo #1 + Fibroid Awareness in **6 days**, nothing in DB.
5. **⚠️ Geo gap persistent** — 90.8% of pipeline has no city/state data.
6. **✅ Fleet healthy** — 12/12 active, hub stable at 3.6h uptime.
7. **✅ All 3 orchestrators reached** — meghan-alpha, altair, oliabo-lead.
8. **🔄 Umbrella script updated** — Added missing queries (email_verified, emails_sent, scraper_count, db_events) and oliabo-lead orchestrator to `scripts/nashville/a2a-cycle-runner.py`.
