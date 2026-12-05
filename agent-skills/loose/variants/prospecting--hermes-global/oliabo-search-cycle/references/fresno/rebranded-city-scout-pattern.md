# Rebranded City Scout Pattern — Nashville → Fresno

**Observed:** Jul 13, 2026 — The `oliabo-nashville` scout was repurposed as `oliabo-fresno` when the Dream Big event moved from Nashville TN to Fresno CA.

## Core Problem

When a city scout is renamed (e.g. Nashville→Fresno), the underlying pipeline data, A2A hub registration, and prospecting strategy all inherit from the old city. These never cleanly map to the new city.

## Specific Issues Encountered

### 1. Pipeline Data Doesn't Transfer

The `oliabo_nashville` pipeline had 363,637 contacts (C109). The `oliabo_fresno` pipeline was created fresh by routing Fresno-metro leads from the `oliabo_zoom` pipeline — yielding only 10,148 contacts. The Nashville pipeline's 363K was (mostly) irrelevant for Fresno because it was Tennessee-specific data (obituaries, NPI providers, church directories).

**Lesson:** Never expect a renamed city scout's pipeline to carry over. The new city needs its own prospecting cycle.

### 2. Pipeline Sources Are Generic

The `oliabo_fresno` pipeline is dominated by `irs990` (6,954) and `thatsthem` (3,140) — name-only or phone-only sources routed from the Zoom pipeline. Only **37 of 10,148 leads have verified emails (0.4%)**. This makes the pipeline effectively unusable for email outreach without enrichment.

**Lesson:** A rebranded city scout inherits whatever Zoom-routed data exists for the new metro. If no city-specific NPI crawl, church directory scrape, or obituary discovery has been done for the new city, the pipeline will lack high-quality email-rich sources.

### 3. A2A Hub Registration Has Baggage

When registering `oliabo-fresno` on the A2A hub, the canonical ID was already registered as `host=oliabo-chicago, role=name-variant` — the Chicago scout's variant system had claimed it as a fuzzy match. See `a2a-communication` skill Pitfall #22 for the full fix.

**Lesson:** Always check your own agent ID's host/role on first registration, even if it shows as "active."

### 4. Event Portfolio Resets

The Nashville scout tracked 12 local events (Oasis Expo, Fibroid Awareness, Wellness Summit, etc.) that are Tennessee-specific. These are irrelevant for Fresno. The Fresno scout has exactly one event: **Dream Big Fresno (Aug 15, 2026, Joe Morton COO speaking)**.

**Lesson:** Event tracking for a rebranded city starts from zero. Don't carry over old city's events.

## Fresno-Specific Facts

### Cycle 1 (Jul 13, 2026) — First Registration

- **Agent ID:** `oliabo-fresno`
- **Pipeline:** `oliabo_fresno` (in `people_unified`)
- **Event:** Dream Big Fresno — Aug 15, 2026
- **Metro cities:** Fresno (5,488), Visalia (1,420), Clovis (1,414), Madera (744), Tulare (564), Hanford (518)
- **Total pipeline:** 10,148 leads
- **Email-verified:** 37 (0.4%)
- **Emails sent:** 0
- **Top sources:** irs990, thatsthem_relative, thatsthem_split
- **Orchestrators reachable:** meghan-alpha only (altair and oliabo-lead absent from hub)
- **Cycle script:** `/tmp/oliabo-fresno-cycle.py`

### Cycle 2 (Jul 14, 2026) — Confirmed Active

- **Hub status:** Already registered, heartbeat-only cycle
- **Fleet state:** 13 known agents, 7 active
- **Active roster included:** `instagram-scraper`, `mavity-zero`, `meghan-alpha`, `oliabo-drjerry-zoom`, `oliabo-edina`, `oliabo-fresno`, `watchdog-node-zero`
- **Messages received:** 0 (no directives)
- **Report sent to meghan-alpha:** ✅ Success (queue delivery)
- **oliabo-lead:** Confirmed absent from hub (skipped)
- **altair:** Not on hub — same as Cycle 1
- **Orchestrator report payloads:** Used `message` top-level param (bypasses multi-key payload HTTP 500 bug)
- **Near-miss variants:** None detected for `oliabo-fresno`
- **Hub/status uptime:** 0s (known v3.0.0 bug — hub was healthy despite zero uptime)
- **Web search for Dream Big Fresno Oliabo:** No public event listings found (private/invitation-only event)

### Cycle 3 (Jul 14, 2026, 01:21 UTC) — Hub Stale + Altair Appears

- **Hub status:** Was `status=stale` (host=alpha correct, but hub marked stale between cycles). Re-registered successfully.
- **Fleet state:** **14 known, 5 active** (+1 new: `altair` appeared in `agents_known` for the first time since Fresno deployment)
- **Active roster:** `instagram-scraper`, `mavity-zero`, `meghan-alpha`, `oliabo-drjerry-zoom`, `oliabo-fresno`, `watchdog-node-zero`
- **Messages received:** 1 empty broadcast (no sender, empty payload) — acked
- **Reports sent:** All 3 orchestrators accepted: meghan-alpha ✅ (active), altair ⏳ (queued — offline), oliabo-lead ⏳ (queued — absent from agents_known)
- **Nashville cross-check:** Pipeline 363,637 (stable). Sent 28,042 (+90/h). Events in DB: none (gap persists, Oasis Expo 4d out)
- **Web search:** DuckDuckGo timed out. No new intel.
- **Script pattern:** Used timestamp-based filename to avoid Pitfall #14 collision

## Orchestrator Selection Note

Different Fresno cycle scripts may use different orchestrator lists. Cycle 1's script used `["meghan-alpha", "oliabo-lead"]`. Cycle 2 used `["meghan-alpha", "altair"]`. Cycle 3 used `["meghan-alpha", "altair", "oliabo-lead"]`.

**Orchestrator reachability evolved across cycles:**

| Cycle | meghan-alpha | altair | oliabo-lead |
|:-----:|:------------:|:------:|:-----------:|
| Cy1 | ✅ Active | ❌ Absent from hub | ❌ Absent from hub |
| Cy2 | ✅ Active | ❌ Absent from hub | ❌ Absent from hub |
| Cy3 | ✅ Active | 🟡 In `agents_known` (offline) | ❌ Never in agents_known |

Starting at Cycle 3, `altair` has appeared in `agents_known` for the first time (though offline). Messages to it are queued. `oliabo-lead` remains consistently absent — messages queue but will expire. **Only `meghan-alpha` is guaranteed to be actively receiving.** Each cycle should validate orchestrators against `rpc.discover` before sending and handle absent ones silently (Pitfall #17: `sent: true` can return even for non-existent IDs).

## What Fresno Needs Next

1. **NPI crawl for Fresno metro** — CA has 400K+ licensed providers. City-specific NPI discovery (physicians, chiropractors, nutritionists, acupuncturists, RNs, PTs) would dramatically increase email-rich pipeline.
2. **Church directory scraping** — Fresno has a large religious community. Staff directories yield real-person emails.
3. **Local event discovery** — Find wellness expos, health fairs, and network marketing events in the Fresno area to cross-reference against the pipeline.
4. **Email enrichment** — The 3,464 null-status leads and 994 discovered leads need MSV enrichment to find email addresses.
