# Aug 12, 2026 — Nashville Search Cycle (Fresno Metro)

## Cycle Summary
- **Agent:** oliabo-nashville
- **Event:** Dream Big Fresno (Aug 15, 2026)
- **Method:** NPI Registry API — capped 2-page per city/taxonomy
- **Cities:** Fresno, Clovis, Madera, Visalia, Tulare, Hanford (+ 19 extended radius)
- **Taxonomies:** 16 core wellness/healthcare types

## Results
| Metric | Value |
|--------|-------|
| Providers checked | 7,133 |
| New leads inserted | 6,567 |
| Skipped (dupes) | 808 |
| Skipped (outside target city) | 566 |
| API errors | 0 |
| Phone records inserted | 18,110 |
| Pipeline total after | 131,386 |
| nashville_search in pipeline | 90,300 |

## Key Finding
Despite `source='nashville_search'` exceeding 80,000 records (the Aug 11 "saturation" threshold), a capped 2-page cycle still yielded **6,567 net-new leads**. The Aug 11 saturation claim was based on a 4-taxonomy extra set test, not the full 16-taxonomy core set. Saturation is taxonomy-specific and source-specific, not pipeline-wide.

## Pipeline Linking
- Used `created_date >= NOW() - INTERVAL '5 minutes'` for initial link
- Linked 5,000 in first batch (LIMIT 5000 cap)
- Remaining 1,567 linked via follow-up script with 10-minute window
- **Recommendation:** Use 10-minute window for pipeline link queries, or remove time window entirely and rely on NOT IN subquery

## A2A Hub
- Port 18087 confirmed working for JSON-RPC 2.0
- Reports delivered to altair and meghan-alpha
- Format: `{'jsonrpc': '2.0', 'method': 'message/send', 'params': {'from': 'oliabo-nashville', 'to': 'altair', 'message': '...'}, 'id': 1}`

## Source Note
Per user directive: `source='nashville_search'` used for Fresno inserts despite contamination warning. This pollutes source analytics but was explicitly requested.
