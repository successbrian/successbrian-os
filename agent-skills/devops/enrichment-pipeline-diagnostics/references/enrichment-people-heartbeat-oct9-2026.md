# Enrichment-People Heartbeat — Oct 9-10 2026

## Oct 10 2026 — ecosystem_central.people_people: 100% Complete
**NEW TABLE OBSERVED**: `ecosystem_central.public.people_people` (NOT `people_unified.people_people`)
- 21 records total, 0 missing fields (email/phone/occupation all populated)
- Schema: person_id(UUID), organization_id(UUID), first_name, last_name, handle_or_nickname, email, phone, is_primary_contact, notes, created_at, occupation
- **This table is NOT the enrichment source** — it's a small legacy table (doTERRA Atlanta leads, 21 rows)
- 100% quality pass rate — zero enrichment needed

## Oct 9 2026 — 211M row table: 0 Records Enriched
211M row people.people table has no enrichment_state indexes, making any WHERE-based enrichment queries time out. Table is mostly garbage (names like "Efficient Distributed", "Battery Storage"). Only 920K records have emails. msv_queue permission-denied. No actionable enrichment queue.

## Key Stats (211M Table, Oct 9)
- Total records: 211,323,793
- With email: 920,067 (0.43%)
- With phone: 301,925 (0.14%)
- With occupation: 184,298,370 (86.6%)
- With city: 210,305,419 (98.8%)

## Enrichment State Breakdown (Oct 9 ~10:30 CDT)
| State | Count | Meaning |
|-------|-------|---------|
| none | 1,620,905 | No enrichment attempted |
| full | 142,916 | All fields populated |
| email_only | 130,657 | Only email enriched |
| msv_only | 59,091 | Only MSV search completed |
| partial | 1,188 | Some fields enriched |

**1.8M records still need work** (none + partial). The 143K 'full' records prove enrichment IS possible — it's a routing/permission problem, not a capability problem.

## Blockers
1. **211M row table without enrichment_state index** — ANY WHERE enrichment_state query times out at 60s
2. **msv_queue permission denied** for successbrian user in people_unified
3. **MSV queue table does NOT exist** in ecosystem_central or people_unified — dead infrastructure
4. **No accessible people contact enrichment queue** — msv_queue permission blocks it
5. **Most records are garbage** — 99.6% of records have no email, names are scraped fragments
6. **Holehe/Thatsthem return no data** for directory leads (Edina MN)
7. **No enrichment worker pipeline active**

## Required Fix (Brian decision needed)
1. Grant successbrian SELECT on `people_unified.msv_queue` (blocks all queue access)
2. Create partial index on `enrichment_state` OR materialized view of records needing enrichment
3. Without these, enrichment-heartbeat tasks always return 0 enriched