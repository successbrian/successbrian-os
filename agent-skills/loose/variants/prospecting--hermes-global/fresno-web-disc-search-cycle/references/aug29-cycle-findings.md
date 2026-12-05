# Fresno Web Discovery — Aug 29 Cycle Findings

## Pipeline State (Aug 29, 2026)

| Metric | Value |
|--------|-------|
| oliabo_nashville pipeline total | 858,654 |
| NPI edge providers inserted today | 811 |
| Meetup.com names extracted | 85 |
| Meetup.com net new | **0** (all 85 already in DB) |
| Verified direct contacts | 1 (Jesse Pichardo) |

## Non-Pipeline Fresno Metro People (Orphan Pool)

| City | Not in oliabo_nashville |
|------|------------------------|
| Fresno | 4,415 |
| Visalia | 484 |
| Clovis | 387 |
| Hanford | 239 |
| Madera | 121 |
| Tulare | 107 |
| **Total** | **5,753** |

**These are people already in `people.people` but not yet linked to `oliabo_nashville` pipeline.** Highest-yield action for next cycle: orphan reconciliation via LEFT JOIN IS NULL.

## NPI Edge Taxonomy Sweep Results

14 taxonomies × 18 Fresno metro cities × 2 pages (0, 200 skip):

| Taxonomy | Result |
|----------|--------|
| marriage family therapist | found |
| professional counselor | found |
| behavior analyst | found |
| pastoral counselor | 0 results all cities |
| speech-language pathologist | 0 results all cities |
| respiratory therapist | 0 results all cities |
| health educator | 0 results all cities |
| community health worker | 0 results all cities |
| addiction medicine | 0 results all cities |
| sports medicine | found |
| preventive medicine | found |
| rehabilitation counselor | found |
| occupational medicine | found |
| home health aide | found |

**811 new providers inserted.** All were already pipeline-linked (684 confirmed linked, 127 in same batch insert with pipeline link).

## Source Verification (Aug 29)

| Source | Status | Notes |
|--------|--------|-------|
| Meetup.com | ⚠️ Dedup-saturated | 85 names, 0 net new |
| findyourtrainer.com | 🔴 Useless | Nationwide pool, no city filter |
| wellness.com | 🔴 0 listings | Site changed/JS-rendered |
| doTERRA | 🔴 Login-gated | "Create Account" wall |
| GrowTherapy | ⚠️ Name-only | ~119 CA names, no city data |
| Blue Moon Yoga | ✅ Working | 4-49 names, re-check weekly |
| Legion Fitness | ✅ Working | 4 names, no direct contact |
| Jesse Pichardo | ✅ Verified | jesse@fresnofitnesstrainer.com, 559-354-3190 |

## Greppable Lessons

1. **Meetup.com dedup is near-complete after 2-3 cycles.** Don't re-scrape without a new angle (event-specific RSVP lists, group organizer pages).
2. **NPI edge taxonomies still have headroom** — 811 new from ~500 API pages suggests ~1-2 more full sweeps before saturation.
3. **Orphan reconciliation is 1000x higher yield** than new discovery in post-saturation state. 5,753 untagged people exist in Fresno metro already.
4. **Jesse Pichardo** is the highest-quality lead found this cycle — real person with verified email AND phone in the same record.
5. **findyourtrainer.com data-url filtering** is the main unlock needed for that source. Each trainer element has a `data-url` attribute with the trainer's profile URL — the city is in the URL slug. Implement that filter to isolate Fresno metro trainers from the national pool.
