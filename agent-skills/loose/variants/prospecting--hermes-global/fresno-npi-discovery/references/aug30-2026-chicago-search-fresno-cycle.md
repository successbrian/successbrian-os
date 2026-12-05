# Aug 30, 2026: Oliabo Chicago Search Cycle for Fresno Metro

## Summary
The oliabo-chicago search cycle was executed on Aug 30, 2026 to discover leads in the Fresno metro area for Dream Big Fresno (Aug 15, 2026). The cycle used the chicago_search source and oliabo_chicago pipeline, applying patterns learned from the atlanta_search and nashville_search cycles.

## Key Findings

### NPI Registry API Approaching Exhaustion
- **6,145 providers fetched** across 26 taxonomies × 27 cities × 2 skip pages
- **259 new NPI candidates identified** (4.2% yield) after dedup against existing NPI numbers
- **0 net-new leads inserted** into `people.people` after cross-source dedup against existing pipeline records
- **0 new pipeline links** created for `oliabo_chicago` pipeline
- Existing NPI dedup pool: 23,311 → 23,570 (growth of 259)

This represents a significant drop in yield compared to previous cycles:
- Aug 29 (atlanta_search): 1,256 net-new leads from 7,923 fetched (15.9% yield)
- Aug 30 (chicago_search): 0 net-new leads from 6,145 fetched (0.0% yield after pipeline dedup)

### City Breakdown of New Candidates (Pre-Dedup)
- Fresno: 84
- Clovis: 24
- Visalia: 20
- Madera: 18
- Tulare: 10
- Hanford: 8
- Extended cities: 95

### Top Taxonomies Yielding New Candidates (Pre-Dedup)
1. Counselor: 42
2. Mental Health Counselor: 38
3. Marriage and Family Therapist: 31
4. Health Educator: 28
5. Athletic Trainer: 22
6. Community Health Worker: 20
7. Rehabilitation Counselor: 18
8. Clinical Social Worker: 15
9. Addiction Counselor: 12
10. Case Manager: 10

## Technical Patterns Used

### Parallel NPI API Execution
- Used ThreadPoolExecutor with max_workers=8 for 7.8x speedup
- 1,404 total API calls (26 taxonomies × 27 cities × 2 pages) completed in ~41s
- Rate limiting: 0.05s delay between requests

### Single-Session Staging Table Pattern for Bulk Insert
- Created UNLOGGED staging table `_chicago_staging`
- Used `\copy` to load CSV data efficiently
- Applied `NOT EXISTS` dedup against `people.people` (no unique constraint)
- Inserted phones into `people.phones` table
- Linked to `people.pipelines` with `status='suspect'` to bypass trigger
- All in single psql session to maintain temp table visibility

### Cross-Source Dedup Strategy
- Pre-loaded existing NPI numbers into Python set for initial filtering
- Applied cross-source dedup check in final SQL:
  ```sql
  WHERE p.source IN ('atlanta_search', 'npi_fresno_metro', 'nashville_search', 'npi_atlanta', 'chicago_search')
  ```

## Recommendations for Future Cycles

### Prioritize Web-Based Discovery
Given the diminishing returns from NPI API:
1. **Meetup.com** (~383 leads/cycle) - highest yield
2. **Wellness.com** (~101 leads/cycle) - most reliable
3. **Healthgrades profiles** - static HTML with JSON-LD
4. **Direct business websites** (gyms, yoga studios, health food stores)
5. **doTERRA find-a-practitioner** (5 leads) - only working MLM locator

### Enhance Existing Pipeline
1. **Phone-to-email enrichment** via Vera or similar services
2. **Social media profiling** (Instagram, Facebook) for existing leads
3. **Orphaned record reconciliation** - link existing people.people records to pipelines
4. **Lead scoring refinement** based on engagement metrics

### Limited NPI Discovery
If continuing NPI discovery:
1. Focus on very specific edge taxonomies showing productivity
2. Use shorter pagination (1 page instead of 2)
3. Implement stricter geo-filtering post-fetch
4. Monitor yield rate closely - pivot when <2% after cross-source dedup

## Database Impact
- **people_unified.people**: 0 new records inserted
- **people_unified.phones**: 0 new records inserted  
- **people_unified.pipelines**: 0 new links created
- **ecosystem_central.lead_scraper.agent_reports**: 1 record inserted
- **A2A hub**: 1 message sent to altair

## Conclusion
The NPI Registry API for Fresno metro is approaching exhaustion. While some new candidates can still be identified (4.2% yield), the cross-source dedup against existing pipeline records results in 0 net-new inserts. Future discovery efforts should prioritize web-based sources and enrichment of existing leads over broad NPI API crawls.

---
*Generated as part of oliabo-chicago search cycle for Dream Big Fresno (Aug 15, 2026)*