# Aug 10, 2026 — Evening Nashville→Fresno NPI Cycle

## Session Summary
- **Scout:** oliabo-nashville (cross-city for Fresno metro)
- **Event:** Dream Big Fresno — Aug 15, 2026
- **Pipeline:** oliabo_nashville | Source: nashville_search
- **Cities:** Fresno, Clovis, Madera, Visalia, Tulare, Hanford + extended 75-mile radius

## Results
| Metric | Value |
|--------|-------|
| NPI providers checked | 6,365 |
| New leads discovered (after dedup) | 5,363 |
| Successfully inserted | 5,363 |
| Pipeline total after cycle | 153,740 |
| Runtime | ~2 minutes |

## City Breakdown
| City | Count |
|------|-------|
| Fresno | 4,584 |
| Visalia | 1,110 |
| Madera | 666 |
| Clovis | 660 |
| Hanford | 423 |
| Tulare | 300 |
| Porterville | 62 |
| Chowchilla | 37 |
| Corcoran | 37 |
| Selma | 31 |

## Critical Bug Fixed: Default Database Mismatch

**Symptom:** Script reported `new_leads_inserted: 0` despite discovering 5,363 candidates. All DB metric queries returned 0.

**Root cause:** The `pg()` helper defaulted to `db="ecosystem_central"` instead of `db="people_unified"`. The `people_unified.people` table does not exist in `ecosystem_central`, so INSERTs targeted the wrong database silently.

**Fix:** Changed default to `db="people_unified"` for all `people_unified` operations.

**Lesson:** When a script touches multiple databases, never rely on a single default. Explicitly pass `db="people_unified"` for `people_unified` tables and `db="ecosystem_central"` for `ecosystem_central` tables.

## Verified Working Patterns
- Chunk size 50 for full-column `people.people` INSERTs
- Orphaned lead reconciliation: 0 recovered (all previously linked)
- Dedup cleanup via CTE with `ROW_NUMBER>()` works correctly
- A2A report delivery: top-level `message` param confirmed working
- All pipeline metrics accurate after DB default fix

## A2A Delivery
- Recipients: altair ✓, meghan-alpha ✓
- Delivery: queue (both confirmed)
- Hub agents known: 16 | active: 16
