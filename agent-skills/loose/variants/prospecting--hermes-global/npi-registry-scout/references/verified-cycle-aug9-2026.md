# Verified Cycle — Aug 9, 2026

## Event
Dream Big Fresno — Saturday, August 15, 2026
Joe Morton (COO) speaking.

## Cycle Configuration
- Agent: oliabo-nashville
- Pipeline: oliabo_nashville
- Source: nashville_search
- Target: Fresno metro + 75-mile radius (CA)
- Cities: Fresno, Clovis, Madera, Visalia, Tulare, Hanford + extended whitelist

## Results

| Metric | Value |
|--------|-------|
| NPI providers checked | 8,836 |
| New leads inserted | 8,130 |
| Phone records inserted | 1,625 |
| Pipeline total before | 65,259 |
| Pipeline total after | 73,389 |
| A2A report | HTTP 200 |
| agent_reports | Written |

## City Breakdown

| City | Count |
|------|-------|
| Fresno | 4,583 |
| Visalia | 1,110 |
| Madera | 665 |
| Clovis | 660 |
| Hanford | 422 |
| Tulare | 300 |
| Extended cities | 200+ |

## Occupations
Physicians, nurse practitioners, social workers, counselors, psychologists, dentists, chiropractors, physical therapists, occupational therapists, dietitians, nutritionists, pharmacists, optometrists, massage therapists, acupuncturists, midwives, physician assistants, registered nurses.

## Lessons

1. **NPI is the primary source.** 8,130 verified leads in one cycle. No other source comes close.
2. **When NPI pool is exhausted, stop web discovery.** Generic web sources produce garbage. Zero new leads is a valid result.
3. **Bug in npi-fresno-discovery-v2.py**: line 142 uses `last_name` instead of `last_raw`. Fixed via `/tmp/` copy + sed.
4. **Cleanup pattern**: delete bad leads by explicit ID list, pipelines first then people.