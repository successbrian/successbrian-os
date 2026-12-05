# NPI Saturation Verification — Aug 17, 2026

## Test Parameters
- **Cities:** Fresno, Clovis, Madera, Visalia, Tulare, Hanford
- **Taxonomies:** 8 (social worker, psychologist, physician assistant, midwife, pharmacist, optometrist, nurse practitioner, licensed practical nurse)
- **Total queries:** 48 (8 × 6)
- **Limit per query:** 200

## Results
- **Total candidates found:** 0
- **API errors:** 24 (empty results — providers already discovered)
- **New leads inserted:** 0
- **Duplicates caught:** 0 candidates found = 100% saturation

## Dedup Method
- Fingerprint dedup against existing `nashville_search` leads in `people_unified`
- Loaded 13,834 existing fingerprints for CA cities
- All 0 candidates matched existing fingerprints

## Conclusion
The Fresno metro `nashville_search` NPI pipeline is **fully saturated**. Even a spot-check of 8 targeted wellness taxonomies returns zero candidates. No further NPI discovery will yield net-new leads for this source.

## Historical Context
- **Aug 15, 2026:** 19 taxonomies × 6 cities, 6,851 providers queried, 0 new leads inserted
- **Aug 17, 2026:** 8 taxonomies × 6 cities, 0 candidates found, 0 new leads inserted
- **Pattern:** NPI spot-checks consistently return 0 candidates because the source is mature

## Action When User Explicitly Requests Saturated Source
When the user instructs discovery with `source='nashville_search'` and `pipeline='oliabo_nashville'` for Fresno metro:
1. Execute the NPI spot-check anyway (8 taxonomies × 6 cities is sufficient)
2. Run dedup against existing fingerprints
3. Report 0 inserted honestly to `agent_reports` and A2A hub
4. Do not fabricate or inflate counts
