---
name: scout-cycle-saturation-check
description: "Saturation checks before expensive scout-cycle discovery."
version: 1.0.0
author: Oliabo Scout Fleet
---

# Scout Cycle Saturation Check

## Philosophy
Don't run NPI discovery, SearXNG crawls, or web scrapes against a pipeline that already contains the full addressable universe for that metro. A saturated pipeline wastes API quota, time, and produces zero net new leads.

## When to Run
Before ANY city-specific discovery cycle:
1. Check total CA leads in the pipeline
2. Check metro-specific lead count
3. Check existing NPI coverage
4. Check search-engine reliability

## Saturation Thresholds

| Metric | Threshold | Action |
|--------|-----------|--------|
| CA leads in pipeline | > 50,000 | Skip NPI discovery |
| Target metro leads | > 30,000 | Pipeline saturated |
| NPI records loaded | > 20,000 | Skip NPI discovery |
| SearXNG timeout rate | > 50% | Skip web discovery |

## Pre-Flight SQL Queries

```sql
-- 1. Total CA leads in this pipeline
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_nashville'
  AND p.state = 'CA';

-- 2. Metro-specific count
SELECT COUNT(*) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_nashville'
  AND p.city IN ('Fresno','Clovis','Madera','Visalia','Tulare','Hanford')
  AND p.state = 'CA';

-- 3. Existing NPI coverage
SELECT source, COUNT(*) FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_nashville'
  AND p.source LIKE '%npi%'
GROUP BY p.source;

-- 4. SOURCE-LEVEL distribution (Aug 27 update — critical for cross-city pipelines)
-- This reveals which sources are under-crawled even when the pipeline is huge
SELECT p.source, COUNT(*)
FROM people.people p
WHERE p.state = 'CA'
  AND LOWER(p.city) IN ('fresno','clovis','madera','visalia','tulare','hanford')
GROUP BY p.source
ORDER BY COUNT(*) DESC;
```

## Decision Tree

```
CA leads > 50,000 AND metro leads > 30,000?
├── YES → Check source-level distribution (query #4 above)
│   ├── Any source with <5,000 records in metro → Run 24-city sweep on that source
│   ├── All sources >5,000 → Pipeline-level saturation real. Skip NPI + SearXNG. Pivot to enrichment.
│   └── Mix → Mixed discovery (saturated sources pivot, under-crawled sources sweep)
└── NO → Proceed with discovery, but batch dedup aggressively.
```

**Critical Aug 27 update:** Pipeline-level saturation can mask under-crawled individual sources. A 743K-lead pipeline can still yield 3,526 net-new from a single source that only has 2,411 prior records in the metro. The source-level check (#4) is the gate.

## Support Files

- `references/aug28-oliabo-nashville-fresno-cycle.md` — Aug 28, 2026 verified cycle: pipeline audit, NPI/Meetup/web results, all-blocked source list, technical patterns (NPI pagination cap, Squarespace+ChamberMaster trap, FindYourTrainer showcase-vs-local).

## Pivots When Saturated

1. **Enrichment** — Phone-only leads → find emails via social profiles
2. **New source types** — Church directories, chamber listings, event attendees, public records
3. **Cross-promo** — Other metros with lower saturation (if scout is active)
4. **Lead scoring** — Re-score existing pool, identify top prospects for outreach
5. **Orphaned lead linking** — When the target pipeline has many CA leads but a large orphan pool exists (leads in `people.people` without `people.pipelines` entries), link them to the target pipeline. This is often the highest-yield pivot when NPI is saturated and web search is blocked in cron mode. Use the detection query and linking pattern documented in `fresno-scout-cycle`.

## Pitfalls

- **Pipeline-level saturation ≠ source-level saturation (Aug 27, 2026)** — When a pipeline has leads from multiple sources, the pipeline total can mask under-crawled individual sources. Always check `SELECT source, COUNT(*) FROM people.people WHERE state='CA' AND LOWER(city) IN (...) GROUP BY source` before declaring saturation.
- **NPI dedup against large pipelines is slow** — Pre-fetch existing names into a set before running INSERT. Batch the IN clause in chunks of 100 tuples.
- **SearXNG is unreliable in cron mode** — Consistent timeouts. Don't block the cycle on web search.
- **Cross-city contamination** — Verify your pipeline's state distribution before claiming "saturation." Nashville pipeline was 100% CA-contaminated (123,675 CA leads, 0 TN leads).

## Verified Finding (Aug 12, 2026)

Cycle: `oliabo-nashville` targeting Fresno metro
- NPI candidates found: 423
- NPI inserted: 0 (all duplicates)
- SearXNG: 0 usable results (timeouts)
- Pipeline: 123,675 CA leads, 62,965 Fresno-specific
- Existing NPI coverage: 41,022 records

**Conclusion:** Pipeline fully saturated. Discovery pivot required.

## Verified Finding (Aug 19, 2026)

Cycle: `oliabo-nashville` targeting Fresno metro via NPI discovery
- NPI queries: 36 (6 cities × 6 taxonomies) — all returned valid results
- NPI inserted: 0 — every provider already existed under `source='nashville_search'`
- `nashville_search` source count in `people_unified`: **112,873 records** (Fresno: 53,827, Visalia: 16,377, Clovis: 10,296, Madera: 9,684, Hanford: 6,381, Tulare: 4,470)
- `ON CONFLICT DO NOTHING` silently suppressed all inserts — script reported success but inserted 0 rows
- Church staff directories (UPC Fresno, Peoples Church, FCBC Fresno, Fresno Bible Church): extracted names but **zero personal emails** (only generic `info@` or placeholders)
- SearXNG: returned Wikipedia/TripAdvisor/YouTube for city-specific queries — no local business pages
- Instagram API: HTTP 429 rate-limited on all username checks
- Craigslist: blocked by Cloudflare

**Conclusion:** Source is **hard saturated** at the database level. The `nashville_search` source already contains virtually every discoverable lead in the Fresno metro. Do NOT run further NPI or web discovery cycles for this metro until the source is pruned or the pipeline is exhausted.

## Verified Finding (Aug 27, 2026) — Source-Specific Saturation Reveals Under-Crawled Sources

Cycle: `oliabo-fresno-scout` running `oliabo_chicago` pipeline cycle for Fresno metro
- Pipeline total: 743,620 (looked saturated)
- Source-level check: chicago_search had only **2,411 prior records** in Fresno metro
- 24-city sweep × 14 wellness taxonomies × 2 skip pages = 700 parallel NPI queries
- Raw fetched: 4,325, duplicates: 799, **net-new: 3,526** (18.5% dup rate)
- Top yielders: fresno +1,107, visalia +718, madera +256, porterville +138, fowler +108

**Conclusion:** Pipeline-level saturation was misleading. The chicago_search source was under-crawled for Fresno metro despite the pipeline having 743K leads from other sources. The 24-city sweep is the standard remedy. See `pipeline-maturity-signals/references/aug27-2026-source-specific-saturation.md` for the full breakdown.

## Pitfalls

- **`ON CONFLICT DO NOTHING` masks zero-insert cycles** — A script reporting "X inserted" after `ON CONFLICT DO NOTHING` may have inserted 0 rows if every candidate was a duplicate. Always verify with a post-insert count: `SELECT COUNT(*) FROM people.people WHERE source = '<your_new_source>'`.
- **NPI API requires URL-encoding for multi-word taxonomies** — `massage therapist` must be encoded as `massage%20therapist` via `urllib.parse.quote()`. Without encoding, the API returns HTTP 200 with 0 results.
- **Church directories in Fresno yield names but no emails** — Sites like UPC Fresno, Peoples Church, and FCBC Fresno have staff pages with real names but only generic `info@` addresses. Do not rely on them for email outreach in this metro.
- **SearXNG returns non-local results for city-specific queries** — Fresno queries returned Czech sites, Wikipedia, and YouTube. Use only as a broadnet URL finder, not a targeted extraction tool.
- **Instagram API rate-limits in cron mode** — All username checks returned HTTP 429 after the first request. Do not batch Instagram profile lookups in a single cron run.
- **`oliabo-nashville` A2A agent is REGISTERED (not NOT-REGISTERED as older skills claim)** — Verified Aug 28, 2026: hub returns `agents_known` and `agents_active` both containing `oliabo-nashville`. Older skill docs (Jul 27 fresno-scout-cycle) said it was "NOT REGISTERED" — that is stale. The agent can be used for Fresno metro discovery cycles.
- **Cross-city scout name lists on A2A are FLEET-WIDE, not state-isolated** — Hub `rpc.discover` shows `oliabo-atlanta`, `oliabo-chicago`, `oliabo-nashville` all as `active` simultaneously. They each own a pipeline; cross-promo to a different city is gated by pipeline state distribution, not hub registration.

## Verified Finding (Aug 28, 2026) — oliabo-nashville on Fresno Metro

Cycle: `oliabo-nashville` registered on hub, ran NPI discovery + Meetup + web crawl for Fresno metro (75-mile radius: Fresno, Clovis, Madera, Visalia, Tulare, Hanford).

**Pipeline audit:**
- `oliabo_nashville` total: 843,766 leads
- `oliabo_nashville` CA leads: 843,752 (99.998% — heavy contamination, but the task *is* Fresno/CA)
- `oliabo_fresno` total: 3,027 (all CA, 99.7% NPI-sourced)
- Fresno metro total in `people.people`: 749,976
- `nashville_search` source in Fresno metro: 115,265 (92% of all 125K `nashville_search` records globally)
- A2A hub: alive, 18 agents known/active, 0 pending messages, register/heartbeat succeeded

**NPI discovery (curl, NOT urllib — urllib fails against NPI API):**
- 6 cities × 10 wellness taxonomies = 60 queries
- Raw fetched: 8,645, unique NPIs: 4,215, after city filter: 3,891
- **Net-new inserts: 2** (only 2 NPI providers in the entire 6-city × 10-taxonomy sweep were not already in `people.people`)

**Meetup.com wellness (Fresno):**
- 116 candidate names extracted from `__NEXT_DATA__` Apollo state
- 18 multi-token names validated and dedup'd
- **Net-new: 0** — all 18 already in `people.people` from prior cycles (sources: `nashville_search`, `atlanta_search`, `meetup_wellness_search`)

**Web discovery — all blocked or saturated:**
- toweryogafresno.com → 404
- bluemoonyogastudios.com → 404
- yogafresno.com, limayogafresno.com, anewdawn.massagetherapy.com → 0-200 chars
- kfsn.com/team/ → 442K nav noise, 0 person data
- getfitvisalia.com → 1 trainer name (Andy Salazar)
- yelp.com search → 826 chars, blocked
- Visalia/Clovis/Tulare/Hanford/Madera chambers → JS-rendered Squarespace, 548K nav shell, 0 extractable members
- clovischamber.com uses ChamberMaster CMS but directory data is API-only (no public endpoint)
- findyourtrainer.com Fresno → 1 actual trainer (Jesse Pichardo); Amy Potter / Joan Mante / Todd Hunter are nationwide marketing showcase trainers, not local
- crossfit franchises, handandstone, restore, herbalife distributor locator → blocked or 0 person data

**Pitfall: NPI pagination safety limit can be reached on large metros**
- fresno/counselor hit the `skip > 5000` safety limit (5,200 fetched) — visalia/counselor fetched 854 of unknown true total. Result: 1,984 Fresno counselors, 1,010 Visalia counselors recorded — likely a fraction of the true universe. Counselors are the largest single taxonomy and may be the last unsaturated niche, but pagination caps prevent full extraction.
- Recommend: use a higher skip cap (10,000) for the `counselor` taxonomy specifically, or query by sub-specialty (e.g., `mental health counselor`, `addiction counselor`).

**Pitfall: Squarespace + ChamberMaster directory pages return 548K of identical nav shell on every category query**
- `clovischamber.com/directory/search/?category=health` and `?category=wellness` and `?category=fitness` all return the same 548K HTML page. The actual member data is in JS state, not in the HTML. Do not waste cycles trying to extract names from these pages.

**Pitfall: `findyourtrainer.com` city pages return a single real local trainer + ~3 nationwide marketing showcase trainers**
- The 3 showcase trainers (Amy Potter, Joan Mante, Todd Hunter) appear on EVERY city page and are not local. Only URLs in the form `/<city>/personal-trainer/<slug>` are real local leads. Filter for the URL pattern, not the name presence.

**Conclusion:** Fresno metro is **fully saturated at every source layer** as of Aug 28, 2026. NPI returned 2 new from 3,891. Meetup returned 0 from 18. Every working web source from prior cycles is now either offline, JS-rendered, or already mined. Recommend pivoting to (a) enrichment of the 747,550 un-pipelined Fresno metro leads, or (b) different verticals not yet covered (real estate agents, church staff with personal emails, MLM consultant blogs).
