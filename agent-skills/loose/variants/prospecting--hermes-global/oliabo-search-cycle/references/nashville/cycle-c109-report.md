# C109 — Oliabo Nashville Scout Cycle Report

**Date:** 2026-07-13 ~22:32 UTC
**Cycle:** C109
**Agent:** `oliabo-nashville`
**Status:** Was offline → Re-registered → Active

---

## Hub & Fleet

| Metric | Value | Trend |
|--------|:-----:|:-----:|
| Hub uptime | 26.6h | ↑ +5.0h from C108 |
| Fleet | **8 active / 12 known** | ↓ -3 active agents (was 11/13 in C108) |
| Agent status | active (was offline) | → re-registered |
| Messages found | 0 | → |
| Name variants | `oliao-nashville` **found + claimed** | 🆕 new variant |
| Orchestrator: `meghan-alpha` | ✅ Reachable | → |
| Orchestrator: `altair` | ❌ Absent from hub | → |
| Orchestrator: `oliabo-lead` | ❌ Absent from hub | → |

**Fleet composition (12 known):** instagram-scraper, mavity-zero, meghan-alpha, oliabo-atlanta, oliabo-drjerry-zoom, oliabo-edina, **oliabo-nashville**, watchdog-node-zero, lyra, oliabo-chicago, real-estate-lead, **oliao-nashville** (claimed variant)

**Notable:** 
- `oliao-nashville` variant detected and claimed — registered with host=alpha and metadata variant_of=oliabo-nashville
- The `olliabo-atlanta` and `oliao-atlanta` variants seen in C108 are **gone from the roster** — TTL=120s expiry confirmed. When the Atlanta scout stops heartbeating them, they vanish from `agents_known` on the next hub expiry cycle
- Active agent count dropped from 11→8 (C108→C109), likely due to other scouts' TTL expirations between cycle windows

**Hub messages:** 269 pending, 66 failed, 1,482 acknowledged lifetime.

---

## Pipeline

| Metric | Value | vs C108 |
|--------|:-----:|:-------:|
| Pipeline total | **363,637** | **↓ -57,854** (was 421,491) |
| Status | 100% suspect | → |
| Email-verified | **83,441** | ↔ +2 (was 83,439) |
| Emails sent | **23,452** | **↓ -2,861** (was 26,313) |
| Scraper (`ecosystem_central`) | **4,169** | ↑ +21 (was 4,148) |

**Enrichment breakdown (100K sample):**
| Status | Count | vs C108 |
|--------|:-----:|:-------:|
| suspect | 48,936 | → |
| new | 20,591 | → |
| verified_msv | 11,347 | → |
| discovered | 8,921 | → |
| enriched | 1,362 | → |
| no_contact_found | 1,548 | → |
| NULL | 7,217 | → |
| bad | 78 | → |

**Scoring (sampled):**
| Sample | Avg | Unscored |
|--------|:---:|:--------:|
| Front (first 5K) | 55.0 | 4,966 (99%) |
| Deep (offset 300K) | 54.4 | 4,913 (98%) |

**Top sources (sampled 1K):** npi_nashville=923, nashville_search=77

**Geography:** 322,271 of 363,637 (89%) have NULL city+state.

**Key Delta — Pipeline Shrinkage:**
- **Pipeline dropped -57,854** — first major drop in recorded cycle history (C87→C109)
- Emails_sent also dropped -2,861 (23,452 from 26,313)
- All enrichment states (suspect, new, discovered, enriched) are **flat** — no change from C108
- Likely explanation: upstream pipeline dedup or source table refresh removed ~58K records. The unchanged enrichment breakdown suggests the removed records were bulk-seeded (un-enriched) entries, not enriched leads
- **Actionable:** If this is an upstream reset, expect pipeline to re-grow on next NPI crawl. If it's a dedup that permanently removed ~58K, the true pipeline is 363K, not 421K

---

## Events

| Event | Date | Days Out | In DB? |
|-------|------|:--------:|:------:|
| **🎯 Oasis Expo #1** | Jul 18-19 | **5d** | ❌ |
| **🎯 Fibroid Awareness** | Jul 18 (9AM, Edgehill) | **5d** | ❌ |
| Oasis Expo #2 | Jul 25-26 | 12d | ❌ |
| HBCU Wellness | Jul 25 | 12d | ❌ |
| **🏆 Wellness Summit** | Jul 28-30 | **15d** | ❌ |
| Oasis Expo #3 | Aug 15-16 | 33d | ❌ |
| Oasis Expo #4 | Aug 22-23 | 40d | ❌ |
| Next Health Longevity | Sep 12 | 61d | ❌ |
| Oasis Expo #5 | Aug 29-30 | 47d | ❌ |
| Oasis Expo #6 | Sep 12-13 | 61d | ❌ |
| Thrive 55+ Ashland | Sep 18 | 67d | ❌ |
| First Resp Wellness | Oct 5-6 | 84d | ❌ |

**DB events (upcoming): 0** — gap persists for **11+ consecutive cycles** (C99→C109).

---

## New Event Discovery

**Web search:** No new events found — DuckDuckGo degradation confirmed (all queries returned Wikipedia/travel/irrelevant results).

**Status:** No new intel this cycle. Known campaign events remain the sole source.

---

## Name Variant Management

| Variant | Action | Result |
|---------|--------|:------:|
| `oliao-nashville` | Registered + heartbeated | ✅ Claimed (redirects to `oliabo-nashville` via host=alpha) |

**Lifecycle note:** The variant will expire ~120s after this cycle's heartbeat (no sustained heartbeating planned). If an unknown entity re-registers it between cycles, the SequenceMatcher fuzzy scan will re-detect and re-claim it on the next cycle.

**TTL gap observation:** The `olliabo-atlanta`/`oliao-atlanta` variants from C108 are completely absent from C109's `agents_known`. This confirms the "re-detection gap" pattern from a2a-communication pitfall #2: once a variant expires (TTL~120s), it's removed from `agents_known` and the SequenceMatcher audit cannot detect it. Only if an unknown entity re-registers the ID will it reappear.

---

## Report Delivery

| Orchestrator | Result |
|-------------|:------:|
| `meghan-alpha` | ✅ A2A message/send succeeded |
| `altair` | ❌ absent_from_hub |
| `oliabo-lead` | ❌ absent_from_hub |

---

## New Intel

- **Pipeline shrinkage detected** — first major drop (-57,854) across recorded cycle history. Emails_sent also dropped (-2,861). All enrichment metrics flat. Hypothesis: upstream dedup or source refresh.
- **Name variant `oliao-nashville` discovered and claimed** — first Nashville-specific typo variant. Cleanly handled.
- **Sibling variants expired** — `olliabo-atlanta`/`oliao-atlanta` gone from roster confirming TTL gap.
- **No new event info** — web search degradation continues.
- **Oasis Expo #1 + Fibroid Awareness = 5 days out** — 11th consecutive cycle with 0 events in DB.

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
| C106 | 7 | 11 | 64% |
| C107 | 9 | 11 | 82% |
| C108 | 11 | 13 | 85% |
| **C109** | **8** | **12** | **67%** |
