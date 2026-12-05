# Cycle C117 — Jul 13, 2026, 21:31 UTC

## Summary
Standard heartbeat/poll cycle. Pipeline grew significantly (+1,702 from C116). Sending resumed at +900. All 3 orchestrators reached. No directives pending. Event gap persists for 20th consecutive cycle.

## Pipeline State

| Metric | Value | vs C116 |
|--------|:-----:|:-------:|
| Pipeline Table | **423,401** | **+1,702** ✅ |
| Status (sampled 100K) | suspect=48,936 / new=20,591 / verified_msv=11,347 / discovered=8,921 / no_contact=1,548 / enriched=1,362 / bad=78 | → stable |
| Email-verified | **83,441** | → (flat) |
| Sent (`email_tracking`) | **29,923** | **+900** ✅ |
| Scraper (`ecosystem_central`) | **4,154** | **+6** |
| Hub Fleet | **10 active / 13 known** | → stable |
| Events in DB | **0 upcoming** (1 past: Brentwood, Jun 26) | Unchanged (gap persists, **20 cycles**) |

## A2A Hub Operations

- **Heartbeat:** ✅ ok (status=active)
- **Inbox:** 0 pending messages — no directives received
- **Fleet:** 10 active / 13 known agents
- **Orchestrators reached:**
  - meghan-alpha: ✅ sent=true
  - altair: ✅ sent=true
  - oliabo-lead: ✅ sent=true
- **Variant 'oliao-nashville':** Was absent from hub roster — re-registered as redirect to canonical agent
- **Hub uptime:** 0s (spurious — known hub v3.0.0 bug, pitfall #13)
- **agent_reports:** ✅ INSERTED_OK

## Observations

### Pipeline Growth (+1,702)
The 423,401 count is substantially higher than C116's 421,699 (+1,702). This likely reflects new NPI data being linked into the pipeline (possibly from the C116 suburb crawl pipeline linking that ran after the C116 report was written, or additional processing by the enrichment pipeline). No new crawl was run in this cycle — this is passive growth.

### Sending Active (+900)
Sent count reached 29,923 (+900 since C116). Rate approximately ~1,800/hr assuming a 30-minute gap between cycles. This is healthy sending activity.

### Scraper (+6)
Oliabo leads in the scraper table grew from 4,148 to 4,154 (+6) — minor organic growth from ongoing scraping pipelines.

## Event Gap (20 cycles — Critical)

**No events inserted into DB since C99.** Zero upcoming events in `people.events` despite the scout-discovered event calendar showing 11 upcoming windows:

| Event | Date | Days Out | In DB? | In Campaign Calendar? |
|-------|------|:--------:|:------:|:---------------------:|
| Oasis Expo #1 🎯 | Jul 18-19 | **5d** | ❌ | ❌ (local) |
| Fibroid Awareness 🎯 | Jul 18 (08:30, Hill Center) | **5d** | ❌ | ❌ (local) |
| Oasis Expo #2 | Jul 25-26 | 12d | ❌ | ❌ (local) |
| HBCU Wellness | Jul 25 | 12d | ❌ | ❌ (local) |
| Wellness Summit 🏆 | Jul 27-30 | **14d** | ❌ | ✅ (campaign) |
| Oasis Expo #3 | Aug 15-16 | 33d | ❌ | ❌ (local) |
| Oasis Expo #4 | Aug 22-23 | 40d | ❌ | ❌ (local) |
| Oasis Expo #5 | Aug 29-30 | 47d | ❌ | ❌ (local) |
| Next Health Longevity | Sep 12 | 61d | ❌ | ❌ (local) |
| Oasis Expo #6 | Sep 12-13 | 61d | ❌ | ❌ (local) |
| Thrive 55+ Ashland | Sep 18 | 67d | ❌ | ❌ (local) |
| First Resp Wellness | Oct 5-6 | 84d | ❌ | ❌ (local) |

**Two events are 5 days out** (Jul 18) with zero DB presence. This gap has now persisted for **20 consecutive cycles** (C99→C117).

## Sources Check

- **NPI Registry API** (HTTPS) — ✅ working (pipeline grew from prior crawl linked data)
- **Echovita.com** (HTTPS) — ✅ working (survivor extraction proven)
- **DuckDuckGo/web_search** — ❌ confirmed useless (returned Baltimore/Russian content)
- **TikTok cross-reference** — ❌ no Nashville-specific results found
- **Eventbrite search** — ❌ returned Wikipedia only

## Technical Notes

- **memory_writer PGPASSWORD workaround needed:** The C117 cycle script's `psql()` helper function does not pass PGPASSWORD env, causing scraper count queries against `127.0.0.1` to fail. Fix: add password parameter to `psql()` for memory_writer queries, or use `~/.pgpass` file.
- **Variant re-registration confirmed working:** `oliao-nashville` was absent from hub roster (120s TTL expired) and was re-registered with `host: oliabo-nashville` redirect.
- **All 3 orchestrators reached** in the same cycle — confirms the C105 recovery pattern is stable.

## Next Cycle Recommendations

1. Consider running a fresh NPI suburb crawl for other underserved areas (Gordon, Lyles, Bon Aqua, Nunnelly)
2. Fix PGPASSWORD in cycle script for scraper count queries
3. Monitor event gap — orchestrator awareness needed for Jul 18 events (5 days out)
