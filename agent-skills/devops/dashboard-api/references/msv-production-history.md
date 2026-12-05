# MSV Enrichment Production History

## 30-Day Production (Jul 23 - Aug 22, 2026)

| Date | MSV Count | % of 10K Goal |
|------|-----------|---------------|
| 2026-07-23 | 25 | 0.25% |
| 2026-07-24 | 15 | 0.15% |
| 2026-07-25 | 30 | 0.30% |
| 2026-07-26 | 25 | 0.25% |
| 2026-07-27 | 13 | 0.13% |
| 2026-07-28 | 1 | 0.01% |
| 2026-08-01 | 315 | 3.15% |
| 2026-08-02 | 3,386 | 33.86% |
| 2026-08-03 | 3,072 | 30.72% |
| 2026-08-04 | 3,051 | 30.51% |
| 2026-08-05 | 5,340 | 53.40% ← PEAK |
| 2026-08-06 | 2,494 | 24.94% |
| 2026-08-07 | 3,679 | 36.79% |
| 2026-08-08 | 1,238 | 12.38% |
| 2026-08-09 | 758 | 7.58% |
| 2026-08-10 | 1 | 0.01% |
| 2026-08-13 | 500 | 5.00% |
| 2026-08-14 | 184 | 1.84% |
| 2026-08-15 | 0 | 0.00% |
| 2026-08-16 | 0 | 0.00% |
| 2026-08-17 | 0 | 0.00% |
| 2026-08-18 | 21 | 0.21% |
| 2026-08-19 | 394 | 3.94% |
| 2026-08-20 | 444 | 4.44% |
| 2026-08-21 | 390 | 3.90% |
| 2026-08-22 | 109 | 1.09% |

## Summary Statistics

- **Total 30 days:** 29,530 MSV enrichments
- **Daily average:** 984/day
- **Peak day:** 5,340 (Aug 5, 2026)
- **Days ≥ 10,000:** 0
- **Days ≥ 1,000:** 6 (all Aug 2-8)

## Pipeline Status (Aug 22, 2026)

**CRITICALLY STALLED** per Lyra/Meghan alerts:
- SearXNG worker: ZERO throughput
- MSV scraper hit rate: 0.0%
- People enricher: ZERO throughput
- Backlogs: 101K MSV Lookup, 465K MSV Enrich, 417K Holehe, 1.8M Enrich, 816K TT Enrich
- Root cause: SearXNG Engine inactive, Holehe inactive, Cloudflare blocking

## Dashboard Configuration

- **MSV Goal:** 10,000/day (hardcoded in dashboard)
- **Enrichment Goal:** 10,000/day
- **Data source:** `people.tasks` where `task_type = 'msv_enrich'`
- **API endpoint:** `/api/v1/leads/enrichment/msv-daily?days=7`
- **30-day endpoint:** `/api/v1/leads/enrichment/daily?days=30`

## Key Learnings

1. **Never hit 10K/day consistently** - peak was 5,340 (53% of goal)
2. **Pipeline crashed after Aug 8** - went from 3,222/day avg to 0
3. **Recovery attempt Aug 18-22** - only 272/day avg
4. **Dashboard must show reality** - 10K goal vs ~272 actual
5. **User wants simple HTML** - "make it fucking work" - no PWA complexity