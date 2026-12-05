---
name: cross-city-event-promo-strategy
description: "Strategy for handling same-day competitor events in other cities - leverage speaker advantages and offline scout opportunities - updated Jul 19, 2026 with stale scout detection."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Cross-City Event Conflict Strategy

When prospecting for an Oliabo event, competitors hosting events on the SAME DATE in OTHER cities can affect messaging strategy.

## Aug 15, 2026 Reference Case (Fresno)\n\n| Event | City | State | Speaker | Strategic Notes |\n|-------|------|-------|---------|----------------|\n| Dream Big Fresno | Fresno | CA | **Joe Morton (COO)** | PRIMARY TARGET ✓ |\n| Women's Wellness & Wealth Expo & Retreat | Atlanta | GA | (None listed) | Same-day competitor |\n\n**Status Jul 27, 2026**: All cross-city scouts (Atlanta, Nashville, Chicago) are NOT REGISTERED on hub. Atlanta pipeline has 0 GA leads (all 100 are CA-contaminated). No viable cross-promo exists due to competitor event on same date plus offline scouts. See `references/ga-cross-promo-status-jul27-2026.md` for ecosystem_central GA wellness data (1,704 leads separate from pipeline).\n\n**Status Aug 29, 2026 (22:38 UTC cycle)**: All 4 city scouts ACTIVE on hub. Atlanta pipeline: 866,570 total (CA: 866,504, GA: 53). Nashville: 859,521 total (CA: 859,482, TN: 1). Chicago: 858,257 total (CA: 858,257, IL: 0). **Dual-event confirmed in BOTH tables**: `public.oliabo_events` has Dream Big Fresno only; `people.events` (legacy) has BOTH Dream Big Fresno + Women's Wellness & Wealth Expo (Atlanta, GA, Aug 15). Must query BOTH tables for complete conflict detection. No viable cross-promo exists due to competitor event on same date AND extreme pipeline contamination (0 IL leads in Chicago, 53 GA leads in Atlanta but competitor blocks cross-promo).

**Aug 12, 2026 Verified Metrics:**\n| Metric | Value |\n|--------|-------|\n| oliabo_atlanta pipeline total | 23,956 |\n| CA-only pipeline | 23,937 |\n| Fresno metro (75-mile radius) | 22,561 |\n| New leads inserted this cycle | 80 (NPI: 66, SearXNG: 14, Bing: 0) |\n| Wellness leads | 855 |\n| MLM leads | 13 |\n| Top source | `atlanta_search` (17,290) |\n| NPI source | `npi_fresno_metro` (5,083) |\n\n**Aug 27, 2026 Verified Metrics:**\n| Metric | Value |\n|--------|-------|\n| oliabo_atlanta pipeline total | 832,116 |\n| CA-only pipeline | 832,087 |\n| GA-only pipeline | 19 |\n| Other/blank state | 10 |\n| oliabo_nashville pipeline total | 837,545 |\n| CA-only pipeline | 837,512 |\n| TN-only pipeline | 0 |\n| Other/blank state | 33 |\n| oliabo_chicago pipeline total | 743,538 |\n| CA-only pipeline | 743,538 |\n| IL-only pipeline | 0 |\n| oliabo_fresno pipeline total | 1,702 |\n| CA-only pipeline | 1,702 |\n| Wellspring metro leads (Fresno, Clovis, Madera, Visalia, Tulare, Hanford) | 1,702 |\n| New leads inserted in latest cycle | 0 (NPI saturated) |\n| Wellness leads (ecosystem_central) | [Query timed out - skipped per cron-mode best practices] |\n| MLM leads (ecosystem_central) | [Query timed out - skipped per cron-mode best practices] |\n| Top source | `atlanta_search` (832,087 CA leads) |\n| NPI source | `npi_fresno_metro` (saturated - 0 new from 5,341 fetched) |
**Technical execution note:** Cross-city discovery does NOT require the target-city scout to be online. The `oliabo-atlanta` agent can insert Fresno leads directly into its own pipeline (`oliabo_atlanta`) with `city='Fresno'`, `state='CA'`, `source='atlanta_search'`. The Dream Big Fresno event targeting is handled downstream by event-specific status values, not by which scout inserted the lead.

## Key Intelligence Points

1. **Speaker comparison** - Atlanta event has no speaker listed. Fresno has COO speaking. This is a competitive advantage for messaging.

2. **Scout status nuance** - Atlanta scout is **STALE/OFFLINE** on hub. Cross-promo opportunity exists because GA contamination has 0 wellness/MLM leads (only 1 record: healthcare-focused). Nashville scout shows **OFFLINE** with 0 pipeline leads (last event: Brentwood TN on Jun 26, 2026). Neither presents viable cross-promo risk.

   See `references/atlanta-scout-stale-jul19-2026.md` for stale detection patterns and action items.
   See `references/atlanta-event-intel-jul20-2026.md` for complete catalog of 13 active GA events and contamination analysis.
   See `references/nashville-event-check-jul20-2026.md` for Nashville scout verification (offline, no Aug 15 event).
   See `references/ga-cross-promo-verification-jul20-2026.md` for verified cross-promo decision (NOT VIABLE).

3. **Query pattern for competitor-state records:**
```sql
SELECT p.first_name, p.last_name, p.city, p.state, p.occupation
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = '<your_pipeline>'
AND UPPER(p.state) IN ('GA', 'TX', 'TN', 'FL', 'OH', 'CO', 'SD', 'PA');
```

### Promotional Messaging (Verified Jul 19, 2026)
```
Joe Morton (COO) confirmed speaker at Dream Big Fresno. 
Atlanta Women's Wellness event has no listed speakers.
Same date. Same focus. Better access. Travel incentives available.
```

## Contamination Threshold Verification (Jul 20, 2026)
**Threshold rule**: Only cross-promo when competitor state has ≥10 wellness/MLM leads with ≥50% email coverage.

| State | Wellness/MLM Leads | Viable? | Notes |
|-------|-------------------|---------|-------|
| GA | 0 | NO | Single GA record is Registered Nurse (Clovis, GA) - healthcare, not wellness/MLM |
| TN | 0 | NO | No wellness/MLM leads found |
| TX | 0 wellness/MLM | NO | Contamination exists but not wellness-focused |
| All states | 0 | NO | Threshold not met |

**Atlanta pipeline analysis (Jul 27):** `oliabo-atlanta` pipeline has 100 leads, all CA-contaminated (0 GA leads). The ecosystem_central dataset contains 1,704 GA wellness/MLM leads (33.7% email coverage) but these are NOT in the oliabo_atlanta pipeline and cannot receive cross-promo. Fresno pipeline has 137,504 total leads with 0 GA wellness/MLM contamination.

Query to verify cross-promo viability:
```sql
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = '<your_pipeline>'
AND UPPER(p.state) = '<competitor_state>'
AND (p.occupation ILIKE '%wellness%' OR p.occupation ILIKE '%fitness%' OR p.occupation ILIKE '%mlm%');
```

## Strategic Recommendations

- Leverage speaker advantage in cross-state messaging
- Target records in competitor states with dual-event messaging
- Highlight that competitor event has no speaker while your event has named speaker (Joe Morton, COO)
- Cross-promo opportunity when competitor scout has EMPTY PIPELINE (Atlanta scout has 0 leads vs Fresno's 117,598)