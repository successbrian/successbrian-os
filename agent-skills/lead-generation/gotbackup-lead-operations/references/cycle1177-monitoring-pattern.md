# Cycle #1177 Lead Monitoring Pattern
**Date**: 2026-09-17 | **Session**: Background monitoring task | **Window**: 1 hour

## Purpose
Template for monitoring newly verified Got Backup cycle leads through the enrichment pipeline. Applied after Cycle #1177 produced 10 verified leads across 4 sources (cslb_contractors, npi_atlanta, health-scout, fresno_search).

## Monitoring Methodology (T+0)
1. **Verify leads in `leads-found.md`** — grep for lead names; confirm all present
2. **Query `people.people`** (people_unified DB) — check `status` field, `extra_data->>'msv_enriched_at'` for enrichment timestamp, `created_date`, `mirror_from` pattern
3. **Query `oliabo_leads`** (ecosystem_central, `lead_scraper` schema) — check if leads entered oliabo pipeline
4. **Check systemic blockers** — query `altair.knowledge_bridge` for enrichment-people messages, service_down alerts, pipeline stalls
5. **Cross-reference** — verify lead source, quality_score, mirror_from to identify backfill vs fresh leads

### Key Queries

**People enrichment status:**
```sql
SELECT id, first_name, last_name, occupation, primary_email, source, status, created_date
FROM people.people
WHERE id IN (LEAD_IDS) ORDER BY id;
```

**MSV enrichment timestamps from extra_data:**
```sql
SELECT id, first_name, last_name,
  extra_data->>'msv_enriched_at' as msv_enriched_at,
  extra_data->>'msv_verified_date' as msv_verified_date,
  extra_data->>'msv_source' as msv_source,
  extra_data->>'mirror_from' as mirror_from
FROM people.people
WHERE id IN (LEAD_IDS) ORDER BY id;
```

**Oliabo_leads check:**
```sql
SELECT id, full_name, source, status, created_at
FROM lead_scraper.oliabo_leads
WHERE id IN (LEAD_IDS) ORDER BY id;
```

**Systemic blockers:**
```sql
SELECT target, source, message, created_at
FROM public.knowledge_bridge
WHERE message ILIKE '%enrich%' OR message ILIKE '%service_down%' OR message ILIKE '%stall%'
ORDER BY created_at DESC LIMIT 20;
```

## Cycle #1177 Results (Sep 17 2026)

### Lead Disposition (10 leads)
| Category | Count | Leads | Sources |
|----------|-------|-------|---------|
| **Enriched** | 4 | Jessica Tran, Vikram Chandra, Sarah Salah, Eva Smorodina | fresno_search (1), health-scout (3) |
| **NOT Enriched (BLOCKED)** | 6 | Susan Hamm, Oscar Rios, Lauren Ramirez, Regina Davis, Melissa Bailey, Jordan Murphy | cslb_contractors (3), npi_atlanta (3) |

### Blocked Lead Pattern
All 6 unenriched leads share these characteristics:
- `status` = empty/null in `people.people`
- `mirror_from` = `lead_scraper.oliabo_leads_backfill` (backfilled, not fresh)
- `quality_score` = 50
- No `msv_enriched_at` in `extra_data`
- No `msv_verified_date` in `extra_data`

These leads were pulled into `people.people` via oliabo_leads backfill but never entered the enrichment pipeline.

### Oliabo_leads Absence
None of the 10 leads appeared in `lead_scraper.oliabo_leads`. This is consistent for cslb_contractors, npi_atlanta, and fresno_search sources — these are found directly in `people.people`, not via the oliabo pipeline. Health-scout leads may appear in oliabo_leads depending on ingestion path.

## Systemic Blockers Confirmed (2026-09-17)

### Critical (block enrichment)
1. **MSV Enrichment STALLED** — 2,273,688 pending, 0 in-progress (03:07 CDT)
2. **msv_queue permission denied** (gamma_fleet) — enrichment queue unreachable
3. **Vera enricher systemd inactive** — process running PID, not systemd-managed
4. **DeepSeek balance NEGATIVE** — hard stop on DS-funded enrichment
5. **Quality gate FAILED** — 0% enrichment completeness (<80% threshold)
6. **Holehe/Thatsthem bot-detected** — bot detection blocking services

### High (pipeline health)
7. **Oliabo sub-agents down since Sep 4** — 69,977 leads stuck at suspect, 0% conversion
8. **Pipeline health STALLED 6 days** — no updates since Sep 11; sources_error=2
9. **Revenue pipeline DEAD since Sep 11** — 0/4 velocity streams
10. **KiloCode gateway DOWN** — 0/15 models, all free fallbacks dead

## Re-check Protocol (T+1 hour)
After 1 hour, re-run queries 2-3 above. If blocked leads still show empty status:
1. Escalate systemic blockers (items 1-6 above) to relevant teams
2. Verify msv_queue permission (gamma_fleet) is resolved
3. Confirm Vera enricher is running via systemd
4. Check DeepSeek balance for hard stop resolution
5. Document any status changes in the monitoring report

## Key Learning
The `status` field in `people.people` is the primary indicator of enrichment state. Empty/null status on backfilled leads (mirror_from `oliabo_leads_backfill`) means they haven't entered the pipeline. When 50%+ of fresh cycle leads show empty status, systemic enrichment blockers are likely — check knowledge_bridge before investigating individual leads.
