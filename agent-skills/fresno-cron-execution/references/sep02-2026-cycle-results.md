# Sep 02, 2026 — Fresno Nashville Search Cycle

**Agent:** oliabo-nashville | **Profile:** oliabo-nashville
**Date:** September 2, 2026

## Sources Run

| Source | Result | Notes |
|--------|--------|-------|
| NPI edge taxonomies (9 × 6 cities) | 54 calls, 18 candidates, **0 inserts** | 99.3% dup rate. All edge taxonomies now saturated. |
| Meetup.com (7 keywords) | 303 names found, **0 inserts** | 100% already in DB. Meetup fully saturated. |
| Web discovery (Wellness.com, Blue Moon Yoga, massagetherapyfresno.com) | **0 new** | All returned 0 results in cron mode. |
| Orphan reconciliation | **+1,198 links** | Existing Fresno metro people linked to oliabo_nashville pipeline. |

## Pipeline State

| Metric | Value |
|--------|-------|
| `oliabo_nashville` total | **883,835** |
| Fresno | 442,210 |
| Visalia | 113,828 |
| Clovis | 100,800 |
| Madera | 51,255 |
| Hanford | 40,614 |
| Tulare | 33,922 |

Pipeline grew: 882,637 → 883,835 (+1,198 from orphans).

## Saturation Conclusion

**FULLY SATURATED** — All discovery sources exhausted. Orphan reconciliation is the only active yield path.

## Delivery

- ✅ A2A hub: sent to `altair`
- ✅ `lead_scraper.agent_reports`: INSERT 0 1 via memory_writer + TCP 127.0.0.1
