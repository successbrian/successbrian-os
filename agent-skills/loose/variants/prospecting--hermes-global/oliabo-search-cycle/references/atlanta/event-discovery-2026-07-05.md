# Event Discovery — Cycle 2026-07-05

## Context
Standard search cycle for the Oliabo Atlanta Scout. Agent was offline coming into this
cycle and revived via stale-agent recovery. Name variant `olliabo-atlanta` found and
claimed. All 3 orchestrators reachable (altair, meghan-alpha, oliabo-lead).

## Hub State
- Total agents: 66 | Active: 7 | Pending messages hub-wide: 953
- Oliabo fleet variants: 19 total | Near-misses: 1 (olliabo-atlanta — claimed)

## Events Discovered

### 1. Men's Health Community Showcase
- **Date:** Thursday, July 9, 2026 — 10:00 AM
- **Location:** Emory Brain Health Center — Neurology, Atlanta, GA
- **Source:** Eventbrite (ticket link active)
- **Relevance:** ✅ General health audience. Monthly educational program.
  Not top-tier for Oliabo prospecting (clinical, not wellness/network-marketing focused).
- **Search query:** `"Men's Health Community Showcase" Atlanta 2026`

### 2. SCW Atlanta MANIA Fitness Pro Convention ⭐
- **Date:** Friday July 31 – Sunday August 2, 2026
- **Location:** Grand Hyatt Atlanta, Buckhead, GA
- **Source:** 10times.com / SCW Fitness Education (scwfit.com/mania/)
- **Relevance:** ⭐ **PRIME Oliabo target.** This is a fitness professional convention
  — trainers, nutritionists, health coaches, wellness entrepreneurs. High overlap
  with Oliabo's target profile (health-conscious, entrepreneurial, network-marketing
  curious). SCW is a nationally recognized certification org with 200K+ trained pros.
- **Search query:** `"SCW Atlanta MANIA fitness convention Buckhead"`

### 3. Longevity, Wellness & Biohacking Expo
- **Date:** Saturday August 29 – Tuesday September 1, 2026
- **Location:** Atlanta, GA (venue TBD)
- **Source:** universe.com / wincalendar.com
- **Relevance:** ⭐ Health enthusiasts, biohackers, longevity-curious audience.
  High overlap with premium Oliabo prospects. The Orlando edition ran Oct 31–Nov 3
  and Dubai runs Nov 14 — this appears to be a touring expo series. Atlanta edition
  is unconfirmed on the organizer's main site (apexmasterexpos.com).
- **Search query:** `"Longevity Wellness Biohacking Expo" Atlanta 2026`

## Search Queries Used

```text
# Primary — broad Atlanta health/wellness
"Atlanta Georgia health wellness events July 2026"
"Atlanta holistic health nutrition wellness meetup July 2026"

# Secondary — specific events found in broad results
"SCW Atlanta MANIA fitness convention Buckhead"
"Longevity Wellness Biohacking Expo Atlanta 2026"
"Men's Health Community Showcase Atlanta July 9 2026 Emory"
```

## Report Delivery
- All 3 orchestrators received `event_discovery_report` (type, agent, cycle_ts,
  event_mentions=3, structured events array) ✅
- Separate `search_cycle_report` sent per standard protocol ✅
- Name variant alert sent to all 3 orchestrators ✅
- Name variant claim notification sent to all 3 orchestrators ✅

## What Worked Well
1. Starting with broad Eventbrite/10times searches, then narrowing to specific events
2. Cross-referencing each event against Oliabo's actual target profile (not just
   "health" but specifically: network marketers, MLM-curious, fitness pros, coaches)
3. Separate event discovery report from the standard cycle report — orchestrators
   can process them independently
4. Web search via standard engine was sufficient; no browser/JS heavy lifting needed
   for this cycle's event data
