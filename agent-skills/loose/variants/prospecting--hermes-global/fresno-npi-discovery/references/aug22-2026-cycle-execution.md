# Aug 22, 2026 — Fresno NPI Discovery Cycle

## Summary
- **New leads inserted:** 374 (source=`atlanta_search`, pipeline=`oliabo_atlanta`)
- **Total taxonomy-city combinations tried:** 253 (4,005 NPI API queries)
- **Total fetched (metro-filtered):** 4,005 providers
- **Total existing (deduped):** 3,631
- **Total new inserts:** 374
- **Pipeline total:** 730,432 (up from 729,985 at cycle start)
- **High-score prospects (≥50, Fresno metro):** 107,866
- **Email coverage (Fresno metro):** 90,454

## Key Finding: Edge Taxonomy Fatigue Requires Batch Rotation

### The Problem
After the 17 core taxonomies were saturated (returned 0 new since Aug 17), the first 60 edge taxonomies (EDGE_BATCH_1 + EDGE_BATCH_2) yielded 1,913 new leads on Aug 21. On Aug 22, continuing with the same edge taxonomies, batch 3 (36 taxonomies × 6 cities) returned 0 new — all 1,167 fetched were already in the database.

### The Solution
When a batch of edge taxonomies returns 0 new, move to a **new set** of edge taxonomies. On Aug 22:
- Batch 1: 36 taxonomies → 279 new
- Batch 2: 36 taxonomies → 37 new
- Batch 3: 36 taxonomies → 0 new (all exhausted)
- Batch 4: 67 NEW taxonomies → 58 new

### Saturation Decision Rule (Updated Aug 22)
- `existing/fetched > 0.99` for ALL 36 taxonomies in a batch → retire ALL 36 and move to the next batch
- `existing/fetched > 0.90` for specific taxonomy → retire that taxonomy
- `existing/fetched < 0.70` → keep using that taxonomy
- **When batch 3 returned 1,167/1,167 = 100% existing, batch 4 used completely new taxonomies and found 58 new**

## Cron-Mode Web Source Status (Aug 22)

### All Blocked or Unproductive
| Source | Status | Notes |
|--------|--------|-------|
| Google Search | ❌ CAPTCHA | curl returns CAPTCHA challenge page |
| DuckDuckGo | ❌ Empty | DDG returns 0 results in cron mode |
| Bing Search | ❌ No results | No useful results, no contact data |
| web_search tool | ⚠️ Low yield | Uses DDG backend, returns Pinterest/Instagram viewers |
| web_extract tool | ❌ Not configured | Error: "Set web.extract_backend to firecrawl, tavily, exa, or parallel" |
| Instagram API | ❌ JSON errors | All 3 wellness usernames return JSON parse errors |
| MLM finder pages | ❌ JS-rendered | Arbonne, Beachbody, Norwex, etc. return JS shells |
| Yelp/Healthgrades/Zocdoc | ❌ JS-rendered | No useful content via curl |
| Chamber directories | ❌ JS-rendered | Fresno Chamber returns JS-heavy page |
| Craigslist | ❌ No results | `search/res` returns empty |
| School directories | ❌ Noise only | Fresno Unified returns nav elements, no staff data |

## Aug 22 Batch Results Detail

| Batch | Taxonomies | Queries | Fetched | Existing | New |
|-------|-----------|---------|---------|----------|-----|
| Batch 1 | 36 | 216 | 1,114 | 835 | 279 |
| Batch 2 | 36 | 216 | 579 | 542 | 37 |
| Batch 3 | 36 | 216 | 1,167 | 1,167 | 0 |
| Batch 4 | 67 | 402 | 1,143 | 1,085 | 58 |
| **Total** | **175** | **1,050** | **4,003** | **3,629** | **374** |

## Productive Taxonomies (Aug 22, not in EDGE_BATCH_1/2)
`audiologist`, `lactation consultant`, `radiologic technologist`, `nurse practitioner (occupational health)`, `doula`, `behavioral medicine physician`, `public health or welfare`, `speech-language pathologist`, `genetic counselor`, `dental hygienist`, `EMT`, `pediatric dentist`, `music/dance therapist`, `family medicine`, `hospice/palliative medicine`, `internal medicine`, `clinical social worker`, `school counselor`, `school psychologist`, `addiction counselor`, `clinical alcohol/drug counselor`, `public health educator`, `clinical research coordinator`, `behavioral health technician`, `mental health technician`, `psychiatric health technician`, `developmental disability social worker`, `geriatric physician`, `neonatal physician`, `pediatric medicine`, `emergency medicine`, `critical care medicine`, `pain medicine`, `geriatric medicine`, `medical genetics`, `nutritional medicine`, `integrative medicine`, `lifestyle medicine`, `hospitalist`, `palliative care`, `substance abuse counselor`, `psychotherapist`, `clinical psychologist`, `hearing instrument specialist`, `medical physicist`, `radiation oncologist`, `allergist`, `immunologist`, `endocrinologist`, `gastroenterologist`, `cardiologist`, `neurologist`, `orthopedic surgeon`, `plastic surgeon`, `family dentist`, `oral surgeon`, `periodontist`, `endodontist`, `orthodontist`, `clinical social work`, `mental health counselor`, `marriage and family therapist`