# NPI Edge Taxonomy Supplement — Aug 26, 2026

## Session Results

Fresno metro (Fresno, Clovis, Madera, Visalia, Tulare, Hanford):
- 8 cities × ~15 edge taxonomies queried
- 772 "new" NPI numbers found (not in existing 20,387 NPI set)
- 137 actually inserted after DB-level NOT IN dedup (many were duplicates from prior cycles)
- Core taxonomies (physician, chiropractor, dentist, NP, PT, massage therapist) are 100% saturated

## Confirmed Productive Edge Taxonomies

| Taxonomy | API Results (Fresno) | New Inserts | Notes |
|----------|---------------------|-------------|-------|
| addiction medicine | ~300+ | 19 | HIGH yield — test first |
| preventive medicine | ~150+ | 39 | Test across all cities |
| counselor | 200 | ~100 | Mental health counselor |
| clinical social worker | ~50 | ~20 | |
| marriage and family therapist | ~30 | ~12 | |
| occupational therapist | ~80 | ~15 | |
| physical therapist | ~120 | ~25 | |
| athletic trainer | ~40 | ~8 | |
| health educator | ~30 | ~5 | |
| sports medicine | ~15 | ~3 | |
| school psychologist | ~10 | ~2 | |
| geriatric medicine | ~12 | ~2 | |
| hospice/palliative medicine | ~8 | ~1 | |
| rehabilitation counselor | ~5 | ~1 | |
| wellness coach | 0 | 0 | No NPI taxonomy code |
| health coach | 0 | 0 | No NPI taxonomy code |
| lifestyle coach | 0 | 0 | No NPI taxonomy code |

## Key Insight

Saturation is taxonomy-specific, not binary. A cycle is "NPI saturated" for core healthcare
taxonomies but edge taxonomies (addiction medicine, preventive medicine, counselor) may still yield
50-200 new providers per city. Always test 15-20 edge taxonomies per cycle.

## Query Pattern

```python
edge_taxonomies = [
    'counselor', 'clinical social worker', 'marriage and family therapist',
    'mental health counselor', 'athletic trainer', 'health educator',
    'sports medicine', 'rehabilitation counselor',
    'addiction medicine', 'preventive medicine',
    'occupational therapist', 'physical therapist',
    'school psychologist', 'geriatric medicine', 'hospice/palliative medicine',
]
for tax in edge_taxonomies:
    for city in ['fresno', 'clovis', 'madera', 'visalia', 'tulare', 'hanford']:
        params = f"version=2.1&state=CA&city={city}&taxonomy_description={urllib.parse.quote(tax)}&limit=200&enumeration_type=NPI-1"
        url = f"https://npiregistry.cms.hhs.gov/api/?{params}"
        # curl the URL, parse JSON, check NPI against existing set
```
