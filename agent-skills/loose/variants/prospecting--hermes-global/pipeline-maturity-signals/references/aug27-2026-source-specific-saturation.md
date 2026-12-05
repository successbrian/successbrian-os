# Pipeline Maturity — Source-Specific Saturation (Aug 27, 2026)

## The Insight
**Pipeline-level saturation ≠ source-level saturation.** When a pipeline has leads from multiple sources, checking only the pipeline total masks under-crawled individual sources.

## Aug 27 Evidence (oliabo-fresno-scout cycle)

| Metric | Value |
|--------|------:|
| `oliabo_chicago` pipeline total | 743,620 |
| `oliabo_chicago` CA leads | 747,203 (city+state) |
| chicago_search source for Fresno metro | 2,411 prior records |
| chicago_search orphans (unlinked) | 0 (all already linked) |
| **24-city sweep × 14 wellness taxonomies × 2 skip pages** | **700 parallel NPI queries** |
| Raw fetched | 4,325 |
| Duplicates filtered | 799 (18.5% dup rate) |
| **Net-new leads inserted** | **3,526** |

### Top City Yielders
| City | New leads |
|------|----------:|
| Fresno | 1,107 |
| Visalia | 718 |
| Madera | 256 |
| Hanford | 251 |
| Clovis | 186 |
| Tulare | 185 |
| Porterville | 138 |
| Fowler | 108 |
| Exeter | 103 |
| Dinuba | 78 |
| Sanger | 66 |
| Lemoore | 59 |

## Pre-Flight Query (Always Run Before Declaring Saturation)

```sql
-- Source-level distribution for the target metro
SELECT p.source, COUNT(*)
FROM people.people p
WHERE p.state = 'CA'
  AND LOWER(p.city) IN ('fresno','clovis','madera','visalia','tulare','hanford')
GROUP BY p.source
ORDER BY COUNT(*) DESC;
```

**Rule of thumb:** If a source has <5,000 records in the target metro AND the pipeline is huge (>50K), that source is likely under-crawled. Run the 24-city sweep with edge taxonomies.

## Sources That Co-Exist in Cross-City Pipelines

The `oliabo_chicago`, `oliabo_atlanta`, `oliabo_nashville`, and `oliabo_fresno` pipelines all contain leads from multiple sources:

- chicago_search (Chicago scout, repurposed for Fresno)
- atlanta_search
- nashville_search
- npi_fresno_metro
- nashville_search_npi
- msv_verified
- fec_donor_*
- ca_dre_roster
- irs990
- fresco_web_search_*
- meetup_wellness_search

**Each source has its own crawl history.** Don't generalize one source's saturation to all sources.

## 24-City Sweep Recipe

```python
CITIES = [
    'fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford',
    'porterville', 'lemoore', 'coalinga', 'sanger', 'corcoran',
    'chowchilla', 'dinuba', 'exeter', 'kerman', 'lindsay', 'parlier',
    'fowler', 'kingsburg', 'selma', 'farmersville', 'reedley',
    'orange cove', 'woodlake', 'cutler'
]
TAXONOMIES = [
    'chiropractor', 'massage+therapist', 'nutritionist', 'dietitian',
    'physical+therapist', 'acupuncturist', 'speech-language+pathologist',
    'optometrist', 'podiatrist', 'audiologist', 'occupational+therapist',
    'health+educator', 'athletic+trainer', 'counselor',
]
# 24 × 14 × 2 skip pages = 672 queries
# Add 1-2 more edge taxonomies → 700 queries
```

## When to Apply

This pattern applies to any cross-city pipeline that accumulates leads from multiple sources over time. The pre-flight query is cheap (<1s) and prevents the 60s+ timeouts that come from NPI queries against saturated-but-not-actually-saturated sources.

**Especially important after:** cross-promo, agent handoff, or when a scout migrates from one city to another (sources are city-scoped but pipelines are not).
