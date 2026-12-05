# Sep 9, 2026 Fresno Metro Cycle Saturation Pattern

## Observation

Running the Oliabo Atlanta search cycle on 2026-09-09 targeting Dream Big Fresno (Aug 15, 2026) across all working sources (Healthgrades individual profiles, LinkedIn web_search for MLM/wellness consultants) yielded **0 net-new leads** after full verification against the `people_unified.people` table.

## Baseline

| Metric | Count |
|--------|-------|
| Fresno metro total (all sources) | 809,008 |
| `atlanta_search` - Fresno metro | 36,967 |
| `oliabo_atlanta` pipeline total | 921,394 |
| `oliabo_atlanta` - metro linked | 820,665 |

## Sources Executed

1. Healthgrades chiropractors by city (Fresno, Clovis, Visalia, Hanford, Madera, Tulare)
2. LinkedIn MLM consultants (Mary Kay, Arbonne, Herbalife, Monat, Beachbody, doTERRA, Norwex, Rodan + Fields)
3. LinkedIn wellness coaches + yoga instructors + personal trainers + nutritionists
4. LinkedIn LMFTs, LCSWs, massage therapists
5. LinkedIn nurse practitioners, physical therapists, LPNs

## Verification Results

All 34 prospects identified from web searches were **already present** in `people_unified.people` with `source='atlanta_search'` and correct metro city geotags. No new records inserted.

## Key Pattern: Source Saturation Detection

When a cycle produces 0 net-new leads after:

1. **Running all productive search patterns** across all 6 Fresno metro cities
2. **Verifying each candidate against `people_unified.people`** (checking LOWER(first_name), LOWER(last_name), LOWER(city), state='CA')
3. **Checking cross-source dedup** across ALL source tags (atlanta_search, npi_fresno_metro, nashville_search, chicago_search, fresno_search, healthgrades_web)
4. **Confirming pipeline saturation** — existing leads already link to `oliabo_atlanta` pipeline

**Then the cycle is SOURCE-SATURATED.** The appropriate action is:

### A. Report Cycle Completion (DO NOT Insert Duplicates)

```sql
-- Report to agent_reports (reliable path)
INSERT INTO lead_scraper.agent_reports (agent_name, report_type, summary, details)
VALUES ('oliabo-fresno', 'fresno_scout_cycle',
  'Atlanta search cycle completed - all sources verified, 0 net-new leads',
  jsonb_build_object('cycle_date','2026-09-09',
    'target_event','Dream Big Fresno Aug 15 2026',
    'sources_executed',ARRAY['Healthgrades chiropractors','LinkedIn MLM','LinkedIn wellness coaches'],
    'prospects_identified',34,
    'prospects_new',0,
    'prospects_already_known',34,
    'fresno_metro_total',809008,
    'atlanta_search_metro',36967,
    'pipeline_total',921394,
    'pipeline_metro_linked',820665,
    'source_saturation','verified')
)::jsonb;
```

### B. Run Orphan Reconciliation (HIGHEST YIELD)

Since web sources are saturated, the only remaining productive strategy is orphan reconciliation:

```sql
INSERT INTO people.pipelines (person_id, pipeline, status, lead_score, city, state, country, entry_method)
SELECT p.id, 'oliabo_atlanta', 'suspect', GREATEST(COALESCE(p.lead_score, 50), 50),
       p.city, p.state, p.country, 'orphan_reconciliation_sep09_2026'
FROM people.people p
WHERE p.state = 'CA'
  AND LOWER(p.city) IN ('fresno','clovis','madera','visalia','tulare','hanford')
  AND NOT EXISTS (SELECT 1 FROM people.pipelines pl 
    WHERE pl.person_id = p.id AND pl.pipeline = 'oliabo_atlanta')
ON CONFLICT DO NOTHING;
```

**Verified result (Sep 7, 2026):** 2,347 orphaned Fresno metro records linked in a single query.

### C. Do NOT Take These Actions

- ❌ Do NOT insert duplicate records into `people.people` — wastes storage, skews counts
- ❌ Do NOT insert duplicate pipeline links — `people.pipelines` has no unique constraint but INSERT 0 N errors clog logs
- ❌ Do NOT continue web searches beyond the verified effective patterns — Tirith per-turn limit (50 calls)
- ❌ Do NOT pivot to NPI API — fully saturated (0 new since Aug 24, 2026)
- ❌ Do NOT pivot to wellness.com / Meetup.com — both resaturated per Sep 3, 2026 follow-up

## Detection Threshold

A cycle is source-saturated when ALL of these are true:

| Condition | Verification |
|-----------|-------------|
| `COUNT(new_leads) = 0` after verification | All candidates already in DB |
| `source_saturation_rate >= 95%` | Cross-source dedup across all relevant sources |
| `existing_pipeline_count` stable | No growth from prior cycles |
| `web_search_calls_used <= 50` | Within per-turn limit |

## Recovery Paths (in priority order)

1. **Orphan reconciliation** — link existing people.people records not yet in `oliabo_atlanta` pipeline
2. **Enrichment pivot** — send Meghan's people-scout pipeline pending names for email/phone enrichment
3. **New verticals** — explore undetected source types (dance studios, law firms, CPA firms)
4. **Vera enrichment** — if Vera comes online, she can enrich phone-only leads with emails
5. **Report and pause** — generate saturation report, pause web discovery until next quarter

## Sep 9, 2026 Cycle Summary

- **New leads inserted**: 0 (all 34 verified prospects already in pipeline)
- **Pipeline growth**: 0 (oliabo_atlanta remained at 921,394)
- **Source status**: Fully saturated for Fresno metro via web discovery
- **Next cycle action**: Run orphan reconciliation; if < 500 orphans found, generate saturation report and pause web discovery