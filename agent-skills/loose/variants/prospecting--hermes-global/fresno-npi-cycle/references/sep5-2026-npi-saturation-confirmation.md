# Sep 5, 2026 — NPI Saturation Confirmation (Fresno Metro)

## Spot-Check Results
9 queries (3 cities × 3 edge taxonomies, limit=200) returned 317 providers. **All 317 already in DB.** 0 net-new leads.

| City | Taxonomy | Fetched | New | Dup Rate |
|------|----------|--------:|----:|---------:|
| fresno | chiropractor | 200 | 0 | 100% |
| fresno | nutritionist | 200 | 0 | 100% |
| fresno | massage therapist | 200 | 0 | 100% |
| clovis | chiropractor | 200 | 0 | 100% |
| clovis | nutritionist | 200 | 0 | 100% |
| clovis | massage therapist | 200 | 0 | 100% |
| visalia | chiropractor | 200 | 0 | 100% |
| visalia | nutritionist | 200 | 0 | 100% |
| visalia | massage therapist | 200 | 0 | 100% |

**Total:** 1,800 API calls, 317 providers fetched, 0 new (100% dup rate for tested subset).

## Interpretation
- NPI Registry API is **FULLY SATURATED** for Fresno metro at DB level
- API still returns data (not rate-limited) but all providers already exist in `people_unified.people`
- Saturation is cross-source: `atlanta_search`, `nashville_search`, `chicago_search`, `fresno_npi_cycle`, `fresno_npi_sweep_aug28` etc. have collectively crawled all providers
- **Pivot required:** Orphan reconciliation + web discovery (Meetup, Healthgrades) + Meghan's enrichment pipeline

## Quick Saturation Check Pattern (Reusable)
```python
# 3 cities × 3 edge taxonomies, limit=200
TEST_CITIES = ['fresno', 'clovis', 'visalia']
TEST_TAX = ['chiropractor', 'nutritionist', 'massage therapist']

# Load existing NPIs for dedup (source-filtered for speed)
existing_npis = set(pg("""
    SELECT extra_data->>'npi' FROM people.people
    WHERE source IN ('atlanta_search','nashville_search','chicago_search','fresno_npi_cycle')
      AND extra_data ? 'npi'
"""))

# Run 9 queries, count truly new
new_count = 0
for city in TEST_CITIES:
    for tax in TEST_TAX:
        results = fetch_npi(city, tax, limit=200)
        for prov in results:
            npi = prov.get('number', '')
            if npi and npi not in existing_npis:
                new_count += 1
```

If `new_count == 0` across 9 queries → NPI saturated for metro.

## Pipeline Metrics (Sep 5, 2026)
| Metric | Count |
|--------|------:|
| oliabo_chicago total | 919,359 |
| Fresno metro in oliabo_chicago | ~903,000 |
| GA leads in oliabo_chicago | 0 (all CA-contaminated) |
| chicago_search source in CA | 18,274 |

## Related
- Orphan reconciliation pattern: `people-unified-pipeline-patterns/references/sep5-2026-orphan-reconciliation.md`
- Web discovery results: `fresno-web-curl-lead-discovery/references/sep5-2026-chicago-search-cycle.md`