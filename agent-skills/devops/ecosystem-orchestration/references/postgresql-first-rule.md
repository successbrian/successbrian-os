# PostgreSQL-First Rule — No Claims Without Queries
# Established: Aug 8, 2026 — Brian corrected Altair on unverifiable data

## The Rule

**If it's not in PostgreSQL, it doesn't exist.**

Every claim about the ecosystem requires a verifiable database query. Training context, Phase 2 memory, and "we found X during setup" are NOT valid data sources. They are noise that leads to false reports, bad decisions, and erosion of trust.

## What This Means

| Before (Wrong) | After (Right) |
|----------------|---------------|
| "51 mobile home listings captured" | `SELECT COUNT(*) FROM real_estate_mobile_homes WHERE status='active'` |
| "11 cash buyers found" | `SELECT COUNT(*) FROM real_estate_buyers WHERE buyer_type='cash'` |
| "DealsDesk lost -$125" | Trace to raw velocity_events, check entity_ids |
| "Phase 2 found X" | Not real unless X is in PostgreSQL |
| "The training identified Y" | Not real unless Y is in PostgreSQL |

## Verification Pattern

1. Every number in a huddle/report must come from a live database query
2. If the table doesn't exist, the data doesn't exist — report the GAP, not the phantom data
3. Test data MUST have identifiable prefixes or flags so it can be excluded
4. Purge test data before it contaminates metrics
5. Trust Brian's intuition — he often knows when numbers don't pass the smell test

## Brian's Words (Aug 8, 2026)

"get rid of all unverifiable data in our ecosystem. it's bull shit that we keep reporting things that never got verified, never got stored. was 'test data', etc. this stinky mess is holding up our future actions and knowledge"

## Implementation

- All huddles query PostgreSQL live — never cite training context
- `altair.issues` descriptions must include the query that produced the finding
- velocity_events: entity_id prefixes `TEST-`, `MKT-`, `LOW-` are banned; purge on sight
- New data tables must exist BEFORE agents report findings from them
