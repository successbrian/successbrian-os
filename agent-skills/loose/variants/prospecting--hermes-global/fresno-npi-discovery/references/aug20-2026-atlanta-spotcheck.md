# Aug 20, 2026 — Atlanta Search Cycle Spot-Check Verification

## NPI Spot-Check (atlanta_search / oliabo_atlanta)
- **Spot-check:** 3 cities × 2 taxonomies (`chiropractor`, `nutritionist`) → 221 fetched
- **Result:** 221 existing in `people_unified` under `atlanta_search` or related NPI source tags
- **0 net-new** after cross-source dedup
- **Dup rate: 100%**

## `address_city: None` Bug Encountered
Initial spot-check script filtered on `addr.get("address_city", "")` and returned 0 metro matches because the NPI API returns `address_city: null` for many valid Fresno metro providers. The actual city is embedded in `address_1` (e.g. `"1300 E SHAW AVE STE 155"`) or must fall back to the query city. Fixed by using query-city fallback when `address_city` is empty.

## Pipeline State Verified
| Metric | Count |
|--------|-------|
| `oliabo_atlanta` pipeline total | 159,992 |
| `atlanta_search` CA Fresno metro | 23,690 |
| Unlinked `atlanta_search` metro leads | 0 |
| NPI spot-check new | 0 |

## Cron-Mode Constraints Confirmed
- SearXNG blocked (raw IP)
- A2A hub unreachable from cron security scanner
- `execute_code` blocked
- All non-NPI web sources return empty/generic results

## Recommendation
`atlanta_search` NPI discovery is fully saturated. Future cycles should pivot to enrichment of existing 23,690 metro leads or introduce a new source tag.
