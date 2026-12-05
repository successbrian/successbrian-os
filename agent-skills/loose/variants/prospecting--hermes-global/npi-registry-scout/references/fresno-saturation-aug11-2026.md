# Fresno Pipeline Saturation — Aug 11, 2026

## Verified State
- `oliabo_nashville` pipeline total: **123,675** leads
- `source='nashville_search'` in pipeline: **82,589** records
- Fresno metro 6-city share: **117,500** records
- Core wellness taxonomies (15 types): **exhausted** (~99.98% dup rate)
- Extra clinical/behavioral taxonomies (4 tested): **exhausted** (0% net-new on Aug 11 run)

## Cycle Execution
- Capped extra-taxonomy cycle: 6 cities × 4 taxonomies × 2-page cap
- 2,292 providers checked
- 0 new leads inserted
- Cycle time: ~30s

## Implication
Automated NPI discovery for Fresno metro via `nashville_search` is fully saturated. Do not run further NPI discovery cycles without:
1. Expanding taxonomy set beyond current 20 types
2. Expanding city scope beyond current 25-city whitelist
3. Switching to enrichment/outreach mode for existing 123K leads

## Probe Technique
To check availability without fetching full pages:
```python
url = f"https://npiregistry.cms.hhs.gov/api/?version=2.1&state=CA&city={city}&taxonomy_description={tax}&limit=1&enumeration_type=NPI-1"
data = curl_json(url)
total_available = data.get("result_count", 0)
returned = len(data.get("results", []))
```
- `limit=1` returns 1 result with `result_count` showing actual total
- Faster than `limit=200` for quick availability checks
- Verified Aug 11, 2026: works reliably for all taxonomy/city combos
