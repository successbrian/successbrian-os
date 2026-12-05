# Business Credit Scout — Sep 17 Cycle

## Context
Business Credit Scout run targeting entrepreneurs/business owners needing business credit.
Social platforms blocked; GitHub commit email extraction was the primary source.

## Source Block Status (Sep 17, 2026)
| Platform | Status | Notes |
|----------|--------|-------|
| Reddit | ❌ 403 | IP-blocked across all business subreddits |
| Twitter/X | ❌ 401 | Requires bearer token |
| HN Algolia (comment search) | ❌ Saturated | 0 new emails across all common prospecting phrases against 9,500+ existing records |
| HN Firebase (about-field) | ⚠️ ~0% yield | 2/40 had emails; 1 was REMOVE email, 1 was low-karma (34) |
| GitHub search/commits (HN Show HN) | ✅ 28% hit rate | **Primary source** |

## HN Show HN → GitHub Commit Pipeline Results
- **HN authors searched:** 25 unique from Show HN stories (business/entrepreneur themes)
- **Valid prospects found:** 7 (28% hit rate)
- **Insert method:** DO-block atomic insert with email-based dedup

### New Prospects Inserted
| Name | Email | HN Handle | DB ID |
|------|-------|-----------|-------|
| John Magro | jmagro44@gmail.com | Jmagro44 | 290636360 |
| Brian Hackett | bkhackett@gmail.com | bhackett | 290636361 |
| Alex Gorbanescu | alex.gorbanescu@yahoo.com | aleeexg | 290636362 |
| Aleksa Mileusnic | aleksa.mileusnic@gmail.com | aleksam | 290636363 |
| Adam Rajnoha | adam@rajnoha.com | arajnoha | 290636364 |
| Baptiste Bouillot | baptiste@ultraviolettes.fr | croustibat | 290636365 |
| Dawid Dawidwk | praca.dawidwk@gmail.com | dawidwk | 290636366 |

### Already in DB (skipped via email dedup)
| Name | Email | Existing Source |
|------|-------|----------------|
| Alberto Cec | alberto.cec@hotmail.com | credit-scout (from Sep 4 session) |
| Arif Hossain | arifhossain.mern@gmail.com | credit-scout (from Sep 4 session) |
| Dariush Abbasi | dariushem@yahoo.com | blog-scout |

## DB Growth
- people.people credit-scout: 9,600 → 9,607 (+7)
- people.emails credit-scout: 9,462 → 9,469 (+7)
- All verified via JOIN query (person.id = email.person_id)

## Key Metrics
- HN Firebase about-field: 0/40 usable (~0%)
- GitHub commit search: 7/25 valid (28%)
- Combined: 7 net-new prospects from 40 HN authors checked
- Duplicate rate: 3/10 candidates already in DB (30%)