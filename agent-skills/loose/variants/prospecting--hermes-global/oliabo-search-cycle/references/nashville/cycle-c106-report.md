# C106 — Oliabo Nashville Scout Cycle Report

**Date:** 2026-07-13 ~15:05 UTC  
**Cycle:** C106  
**Agent:** `oliabo-nashville`  
**Status:** Active (re-registered from offline)

---

## Hub & Fleet

| Metric | Value | Trend |
|--------|:-----:|:-----:|
| Hub uptime | 15.1h | → stable |
| Fleet | 7 active / 11 known | ↓ −1 from C105 (8/11) |
| Agent status | active | — |
| Messages found | 0 | → |
| Name variants claimed | None | → |
| Orchestrator: `meghan-alpha` | ✅ Reachable | → |
| Orchestrator: `altair` | ❌ Absent | ↓ (was back in C105) |
| Orchestrator: `oliabo-lead` | ❌ Absent | ↓ (was back in C105) |

**Fleet composition (11 known):** instagram-scraper, mavity-zero, meghan-alpha, oliabo-drjerry-zoom, oliabo-edina, **oliabo-nashville**, watchdog-node-zero, lyra, oliabo-atlanta, oliabo-chicago, real-estate-lead

---

## Pipeline

| Metric | Value | vs C105 |
|--------|:-----:|:-------:|
| Pipeline total | **416,126** | → (flat, 6th consecutive cycle) |
| Status | 100% suspect | → |
| Email-verified | **83,433** | → (flat) |
| Emails sent | **19,036** | → (paused) |
| Scraper (`ecosystem_central`) | **4,142** | → (flat) |

**Enrichment breakdown (100K sample):**
| Status | Count |
|--------|:-----:|
| suspect | 48,936 |
| new | 20,591 |
| verified_msv | 11,347 |
| discovered | 8,921 |
| enriched | 1,540 |
| no_contact_found | 1,370 |
| NULL | 7,217 |
| bad | 78 |

**Scoring (sampled):**
| Sample | Avg | Unscored |
|--------|:---:|:--------:|
| Front (first 5K) | 50.1 | 0 |
| Deep (offset 300K) | 55.0 | 4,792 (96%) |

**Top sources (sampled 1K):** oliabo=355, nashville_search=77, nashville_tennessean=73, searxng_nashville_cron=70, linkedin=69

**Geography:** 378,038 of 416,126 (91%) have NULL city+state — bulk-seeded from non-NPI sources.

---

## Events

| Event | Date | Days Out | In DB? |
|-------|------|:--------:|:------:|
| **🎯 Oasis Expo #1** | Jul 18-19 | **5d** | **❌** |
| **🎯 Fibroid Awareness** | Jul 18 (9AM, Edgehill) | **5d** | **❌** |
| Oasis Expo #2 | Jul 25-26 | 12d | ❌ |
| HBCU Wellness | Jul 25 | 12d | ❌ |
| **🏆 Wellness Summit** | Jul 28-30 | **15d** | **❌** |
| Oasis Expo #3 | Aug 15-16 | 33d | ❌ |
| Oasis Expo #4 | Aug 22-23 | 40d | ❌ |
| Next Health Longevity | Sep 12 | 61d | ❌ |
| Oasis Expo #5, #6, Thrive, First Resp | Aug-Oct | 33-84d | ❌ |

**DB events (upcoming): 0** — gap persists for 8 consecutive cycles (C99→C106).

**📌 Critical:** Oasis Expo #1 + Fibroid Awareness are both 5 days out and neither exists in the events DB. This is the highest urgency since tracking began.

---

## Report Delivery

| Orchestrator | Result |
|-------------|:------:|
| `meghan-alpha` | ✅ A2A message/send succeeded |
| `altair` | ❌ absent_from_hub |
| `oliabo-lead` | ❌ absent_from_hub |
| `lead_scraper.agent_reports` | ✅ INSERT OK |

---

## New Intel

- **Web search (DuckDuckGo):** No new Nashville event information found. Zero Oliabo-related results. Confirms known DuckDuckGo limitation.
- **Fleet health:** 7/11 active — second-lowest point in tracked history (C103 was lowest at 7/11, C104 rebounded to 11/11).
- **Orchestrator intermittence confirmed:** Both `altair` and `oliabo-lead` returned in C105 after 5-cycle absence, then disappeared again in C106. This proves the pattern is **intermittent**, not simply "temporary." Re-test every cycle; do not hard-prune, but also do not assume recovery is permanent.

---

## Fleet Health History

| Cycle | Active | Known | % Active |
|:-----:|:-----:|:-----:|:--------:|
| C100 | 12 | 12 | 100% |
| C101 | 11 | 12 | 92% |
| C102 | 8 | 11 | 73% |
| C103 | 7 | 11 | 64% |
| C104 | 11 | 11 | 100% |
| C105 | 8 | 11 | 73% |
| **C106** | **7** | **11** | **64%** |

Trend: Decline → partial rebound → renewed decline. The fleet has not sustained peak health since C100.
