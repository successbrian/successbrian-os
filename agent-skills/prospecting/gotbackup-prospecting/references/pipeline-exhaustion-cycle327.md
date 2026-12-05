# Pipeline Source Status — Cycle #328 (Aug 11, 2026)

## 🔄 MAJOR CORRECTION: PIPELINE NOT EXHAUSTED

**Previous assessment (Cycle #327):** Pipeline exhausted. All traditional sources dry.

**Correction (Cycle #328):** The `people_unified.people.people` table was COMPLETELY OVERLOOKED in the pipeline assessment. This table contains **1,679 MN-based prospects in target Got Backup professions with verified emails** — providing a **100+ cycle runway** at 10 leads/cycle. The pipeline bottleneck was a visibility/assessment error, not a data problem.

## Newly Active Sources

### `people_unified.people.people` — PRIMARY RESERVOIR
- **Status:** ✅ ACTIVE — 1,679 MN prospects with emails
- **Professions:** Personal trainers, pastors, massage therapists, yoga instructors, chiropractors, insurance agents, nutritionists, teachers, nurses
- **Query pattern:** Filter by state='MN', primary_email IS NOT NULL, occupation matches target keywords, deceased IS NOT TRUE
- **De-duplication required:** Cross-reference emails against leads-found.md (DB has duplicates across different person IDs)
- **Runway:** ~168 cycles at 10 leads/cycle

## Exhausted Sources

### `oliabo_edina_leads` (people_unified database)
- **Status:** ❌ FULLY EXHAUSTED
- **Records:** 13/13 total (10 deployed, 3 without contact info)
- **Remaining:** IDs 10, 12, 13 — no verified emails/phones — not viable for outreach
- **Grade A:** All deployed (IDs 10-18, 99-101, 103, 105, 107, 109, 112)
- **Grade B with emails:** All deployed (IDs 102, 104, 106, 108, 110-137, 141)
- **Remaining:** ~12 Grade B/C records without contact info (IDs 138, 139, 140, 142, 143) — not viable for outreach

### Psychology Today — Edina Directory
- **Status:** ❌ FULLY CLOSED
- **Pages:** 34 pages, ~680 therapist listings
- **Deployed:** All across Cycles #127-#325
- **Last harvest:** Cycle #325 (Edina page 34 cleanup complete)

### `people_unified.lead` table
- **Status:** ❌ NO MN DATA
- **Total records:** 5,033
- **Content:** FL real estate agents + crypto intelligence leads
- **MN geo-data:** None with emails. City/state fields mostly empty for records with emails.
- **Pipeline tags:** `real_estate`, `crypto_intelligence` — not Got Backup relevant

### `ecosystem_central.people_people`
- **Status:** ❌ EMPTY
- **Records:** 0

### `ecosystem_central.contacts`
- **Status:** ❌ NO MN DATA
- **MN records with emails:** 0

### `ecosystem_central.active_prospects`
- **Status:** ❌ EMPTY

## Blocked Sources (Need Tooling Upgrade)

### Psychology Today — Bloomington (Pages 2-9+)
- **Status:** 🔒 BLOCKED — Needs browser automation
- **Page 1:** Complete (17 deployed across Cycles #324-#325)
- **Pages 2-9+:** ~140-160 fresh therapists
- **Blocker:** SearXNG can search PT directory pages but cannot EXTRACT JavaScript-rendered content. The `web_extract` tool returns nothing for PT URLs. Browser-based scraping (Playwright/Browserbase) required.

### Psychology Today — Minneapolis
- **Status:** 🔒 BLOCKED
- **Estimated:** ~20+ pages × ~17 deployable = **~340 fresh therapist leads**

### Psychology Today — St Paul
- **Status:** 🔒 BLOCKED
- **Estimated:** ~10+ pages × ~17 deployable = **~170 fresh therapist leads**

### Psychology Today — Duluth
- **Status:** 🔒 BLOCKED
- **Estimated:** ~5+ pages × ~17 deployable = **~85 fresh therapist leads**

## Degraded Sources

### Web Search (SearXNG Backend)
- **Status:** ⚠️ DEGRADED for local prospecting
- Queries for local businesses (e.g., "Edina MN wellness coach email") return Wikipedia, Minnesota.gov, or empty results
- No LinkedIn, Google Maps, Yelp, or business directory extraction capability
- `site:linkedin.com` queries return empty
- `web_extract` tool does not work with SearXNG (`SearXNG is a search-only backend`)

## Total Available (with Browser Automation)

| City | Pages | Est. Deployable |
|------|-------|-----------------|
| Bloomington | ~9 | ~140-160 |
| Minneapolis | ~20+ | ~340 |
| St Paul | ~10+ | ~170 |
| Duluth | ~5+ | ~85 |
| **TOTAL** | | **~700-800** |

At 10 leads/cycle: **70-80 cycles** (~4 months of daily heartbeats).

## Enrichment Backlog

- **Total:** 79 leads need email + phone enrichment
- **Composition:** ~76 from PT Edina directory (phone-only) + 3 from Cycle #327 (no contact info)
- **Recommended:** n8n workflow with Hunter.io, PeopleDataLabs, or Clearbit API

## Recommendations (Priority Order)

1. **BROWSER AUTOMATION (CRITICAL PATH):** Enable `browser` toolset. Scrape Bloomington PT pages 2-9+ first (quickest win). Then expand to Minneapolis, St Paul, Duluth.
2. **n8n ENRICHMENT:** Build automated enrichment for 79-lead backlog. Even 50% success = ~40 deployable leads.
3. **GOOGLE MAPS/YELP SCRAPING:** Build scraper for local wellness/fitness businesses. Keywords: "massage therapist Edina," "personal trainer Bloomington," etc.
4. **REFERRAL PARTNER VERTICAL:** CPAs, financial advisors, insurance agents who serve self-employed professionals.
5. **CONTENT-DRIVEN PROSPECTING:** LinkedIn posts, local business forums — inbound leads supplement outbound scraping.
