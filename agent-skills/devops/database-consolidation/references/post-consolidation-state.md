# People Table Consolidation (Jun 2026)

## Current State After Migration

| Table | Source | Rows | Migrated | Action |
|-------|--------|------|----------|--------|
| `people.people` | Main table | 198,400,870 | +1,141,603 from clean | Canonical |
| `people.people_clean` | Snapshot | 1,141,603 | **Migrated** | ✅ DROPPED (Jun 26) |
| `people.people_mn_realtors` | Snapshot | 0 | N/A | ✅ DROPPED (Jun 26) |
| `ecosystem_central.lead_scraper.people_unified` | Legacy | ~14K | Migrated (2,020 new) | ✅ DROPPED (Jun 26) |
| `ecosystem_central.pipeline.tasks` | Legacy | 0 | N/A | ✅ DROPPED (Jun 26) |
| `people.people_join_edina_snapshot` | Staging | 263 | Migrated | ✅ DROPPED (Jun 26) |
| `people.people_view` | View | — | — | ✅ DROPPED (Jun 26, depended on people_clean) |

## Geo Tags After Consolidation

| Tag | Records | Notes |
|-----|---------|-------|
| `geo:uk` | 2,977,140 | UK prospecting |
| `geo:edina_25mi` | 197,654 | Primary vetting zone |
| `geo:edina_50mi` | 1,552 | Extended zone (includes Prior Lake) |
| `geo:prior_lake` | 0 | Remapped to edina_25mi/50mi |

## Priority Enrichment Tags (Jun 28)

| Tag | Records | Target |
|-----|---------|--------|
| `priority:altair` | 5,777 | High-value health/wellness (score >= 60 or industry keywords) |
| `priority:drjerryzoom` | 666 | Wellness/spa/massage professionals |

## Edina Prospects Available for Vetting

- **Total with geo:edina_25mi tag:** 197,654 records
- **With lead_score >= 40:** 252 records ready
- All retained in `people.people` with proper tags and lead scores
- overnight-enrichment.py queries correctly against `people.people` with priority ordering

## Table Structures for Deduplication

### people.people (canonical)
- **Unique constraints:** Only `people_new_pkey` on `id`
- **Indexes:** `idx_people_primary_email` (btree, NOT unique)
- **Strategy:** Use `WHERE NOT EXISTS` subquery for deduplication, NOT `ON CONFLICT`

### Migration Verification Queries

```sql
-- Check Edina prospects exist
SELECT COUNT(*) FROM people.people WHERE 'geo:edina_25mi' = ANY(tags);

-- Check priority tags
SELECT COUNT(*) FROM people.people WHERE 'priority:altair' = ANY(tags);
SELECT COUNT(*) FROM people.people WHERE 'priority:drjerryzoom' = ANY(tags);

-- Verify no dependencies on dropped tables
SELECT COUNT(*) FROM pg_depend d JOIN pg_class c ON d.objid = c.oid 
WHERE d.refobjid = 'people.people_clean'::regclass::oid;
-- Returns 0 if no dependencies

-- Find any remaining references in scripts
grep -rn "people_clean|people_view" /home/successbrian/.hermes/profiles/ --include="*.py" --include="*.sh"
```

## FK Constraint Notes

- `people_unified.people.tasks` → `people.people(id)` ✅ Valid FK
- Cross-database FKs are not supported - dropped `ecosystem_central.pipeline.tasks`

## Script Rewiring Completed

| Script | Change | Status |
|--------|--------|--------|
| `/home/successbrian/.hermes/profiles/oliabo-edina/scripts/overnight-enrichment.py` | `FROM people.people_clean` → `FROM people.people`, added priority ORDER BY | ✅ Patched |
| `/home/successbrian/.hermes/profiles/oliabo-drjerry-zoom/scripts/drjerry-enrichment.py` | New script for priority wellness prospects | ✅ Created |

## Cleanup Checklist (See `references/post-consolidation-cleanup-checklist.md`)

1. ✅ Identify empty/migrated tables
2. ✅ Check dependencies (views, FKs) - dropped `people_view` first
3. ✅ Drop tables with CASCADE
4. ✅ Verify no code references to old tables
5. ✅ Confirm data exists in target table
6. ✅ Add priority enrichment tags for multi-agent routing