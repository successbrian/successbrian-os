# Nashville Scout Cycle — Jul 13, 2026 (01:35 UTC)

## Cycle Summary

| Aspect | Detail |
|--------|--------|
| Cycle time | 2026-07-13T01:35:00Z |
| Cycle number | Post-C101 (C101 was ~01:21Z same day) |
| Agent | oliabo-nashville |
| Pre-status | `offline` |
| Post-status | `active` |
| Hub uptime | 10.6h (restart detected — was 53.9h at C99) |
| Fleet | 11 known, 8 active, 3 offline |

## Pipeline

| Metric | Value | Δ from C101 |
|--------|:-----:|:-----------:|
| Pipeline total | **416,049** | → (same) |
| Email-verified | **83,433** | +5 |
| Emails sent | **19,036** | **+2,564** 🚀 |
| Status | 100% suspect | → |
| Missing city/state | 378,038 (95.4%) | → |
| Front scoring (5K) | avg 50.1, 0 unscored | Different slice |
| Deep scoring (5K) | avg 55.0, 4,792 unscored | → |

### Enrichment Signal (top)

| Status | Count |
|--------|:-----:|
| suspect | 48,936 |
| new | 20,591 |
| verified_msv | 11,347 |
| discovered | 8,921 |
| (null) | 7,217 |
| enriched | 1,540 |
| no_contact_found | 1,370 |
| bad | 78 |

### Top Sources (sample of 1000)

| Source | Count |
|--------|:-----:|
| `npi_nashville_Physical_Therapist` | 783 |
| `irs990` | 217 |

### Scraper (ecosystem_central)
- **4,142** Nashville leads in `lead_scraper.oliabo_leads`

## Hub Communication

| Operation | Result |
|-----------|--------|
| Register | OK (was offline) |
| Heartbeat | Verified |
| Poll | 0 messages |
| Ack | no_messages |
| Name variants | None found |

## Orchestrator Report Delivery

| Orchestrator | Result |
|-------------|:------:|
| **meghan-alpha** | ✅ sent |
| **altair** | ❌ absent_from_hub — not in agents_known |
| **oliabo-lead** | ❌ absent_from_hub — not in agents_known |

**Notable**: altair and oliabo-lead disappeared from the hub registry after the restart. Only meghan-alpha was reachable.

## Events (as of Jul 13)

| Event | Date | Days |
|-------|:----:|:----:|
| **🚨 Oasis Expo #1** | **Jul 18-19** | **5** |
| Fibroid Awareness | Jul 18 | 5 |
| Oasis Expo #2 | Jul 25-26 | 12 |
| HBCU Wellness | Jul 25 | 12 |
| Wellness Summit | Jul 28-30 | 15 |
| Oasis Expo #3 | Aug 15-16 | 33 |
| Oasis Expo #4 | Aug 22-23 | 40 |
| Oasis Expo #5 | Aug 29-30 | 47 |
| Next Health Longevity | Sep 12 | 61 |
| Oasis Expo #6 | Sep 12-13 | 61 |
| Thrive 55+ Ashland | Sep 18 | 67 |
| First Resp Wellness | Oct 5-6 | 84 |

**⚠️ DB events gap**: 0 upcoming events in `people.events` vs 12 campaign events.

## Key Signals

1. **🚀 Outreach surge**: Emails sent jumped +2,564 since C101 — significant mailing activity
2. **Hub restart (3rd variant)**: Different from Jul 7 and Jul 12 restart patterns — some agents (altair, oliabo-lead) fully absent from registry
3. **Oasis Expo #1 in 5 days**: Nearest major prospecting opportunity
4. **Pipeline stable**: No new insertions since C101 — pipeline growth paused
5. **Pending messages collapsed**: 16 (down from 1,401) — clear restart indicator
