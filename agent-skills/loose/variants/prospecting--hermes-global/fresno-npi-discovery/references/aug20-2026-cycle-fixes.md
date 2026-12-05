# Aug 20, 2026 — Fresno Search Cycle Results (Nashville Scout)

## NPI Spot-Check
- 6 queries across 3 cities × 2 taxonomies (`chiropractor`, `nutritionist`)
- 208 providers fetched, **208 already exist** in `people_unified`
- **0 net-new** after cross-source dedup (`nashville_search`, `npi_fresno_metro`, `npi_visalia`, `npi_clovis`, `npi_madera`, `npi_hanford`, `npi_tulare`, `npi_fresno_metro_dreambig`, `npi_fresno_chicago`, `nashville_search_npi`)
- **Dup rate: 100%**

## NPI API `address_city` Bug
Fresno chiropractor results included providers where the LOCATION address had `address_city: null` despite valid `address_1` strings containing the full address. Initial spot-check script filtered on `addr.get("address_city", "")` and discarded these valid providers, returning 0 metro matches. Fixed by falling back to the first address in the array when `address_city` is empty.

## Pipeline Audit
| Metric | Count |
|--------|-------|
| `oliabo_nashville` pipeline total | 292,095 |
| `nashville_search` leads in CA Fresno metro | 102,745 |
| Top sources in pipeline | `nashville_search` (102,745), `msv_verified` (93,210), `nashville_search_npi` (41,489), `npi_fresno_metro` (27,129) |

## Alternative Methods Attempted (All Failed)
| Method | Result |
|--------|--------|
| `web_search` Fresno wellness businesses | Useless — Wikipedia, tourism, generic MLM articles only |
| Direct business site visits (chiros, yoga) | Generic `info@`/`contact@` emails only; staff names already in DB under `atlanta_search` |
| Meetup.com Fresno wellness events | Events found in Apollo state, but no organizer contact info extractable without deep parsing |
| Fresno Unified staff directory | JS-rendered, no staff data in initial HTML |

## Recommendation
NPI discovery fully saturated for `nashville_search` in Fresno metro. Pivot to enrichment of existing 102,745 leads (phone-to-email, social vetting, lead-score boost) or introduce a new source tag for future discovery cycles.
