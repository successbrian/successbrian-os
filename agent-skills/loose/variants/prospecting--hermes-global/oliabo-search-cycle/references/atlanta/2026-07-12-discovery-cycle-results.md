# Atlanta Discovery Cycle — 2026-07-12 05:03 UTC

## Summary
- **Pipeline before:** 408,461
- **Pipeline after:** 418,923 (+10,462)
- **New leads inserted:** 10,459
- **A2A report:** Sent to meghan-alpha

## New Lead Sources

### 1. NPI Atlanta Suburb Crawl — 10,456 providers
- 38 Atlanta metro suburbs × 10 wellness taxonomy categories
- 380 API queries, 0 errors, ~105s total
- Source: `npi_atlanta_suburb`
- Lead score: 55
- All linked into `oliabo_atlanta` pipeline

**Top 10 suburbs by yield:**
| Suburb | Providers |
|--------|-----------|
| Marietta | 421 |
| Decatur | 421 |
| Alpharetta | 406 |
| Lawrenceville | 383 |
| Roswell | 381 |
| Duluth | 376 |
| Smyrna | 334 |
| Woodstock | 333 |
| Suwanee | 333 |
| Sandy Springs | 321 |

**Full yield:** All 38 suburbs produced 71+ providers each.

### 2. SPDL Church Staff — 3 new real-person emails
- Second-Ponce de Leon Baptist Church (spdl.org/staff)
- 14 staff emails found on page, 3 new inserted (3 already existed from prior cycles)
- **Tiffany Baumstark** — Director of Events & Administrative Systems
- **Allie Osborne** — Minister of Missions & Children's Discipleship
- **Chris Boltin** — Church Administrator
- Source: `atlanta_church_staff`, score: 55

## Enrichment Distribution (100K sample)
- unprocessed (null): 37,760
- enriched: 34,867
- suspect: 25,392
- new: 1,168
- no_contact_found: 737
- bad: 31
- discovered: 30
- hallucinated: 15

## Events
18 upcoming events in DB through Nov 2026. No new events discovered this cycle.

## Hub Telemetry
- Uptime: 207,773s (57.7h)
- Fleet: 10 known, 10 active
- Pending messages: 1,504
- No hub restart
