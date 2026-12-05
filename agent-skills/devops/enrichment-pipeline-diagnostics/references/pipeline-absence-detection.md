# Pipeline Absence Detection

**Discovered**: Oct 31 2026

## The Pattern

When enrichment pipeline produces zero results, **DO NOT assume the tables are just empty**. Verify they exist first.

## Check

```
psql -h localhost -U successbrian -d ecosystem_central -t -A -c "SELECT tablename FROM pg_tables WHERE schemaname='public' AND tablename IN ('msv_queue','holehe_results','thatsheim_results') ORDER BY tablename;"
```

## Interpretation

- **Zero rows**: Pipeline infrastructure COMPLETELY ABSENT — not empty, but deleted or never created. Do NOT loop on queries against missing tables. Classify as "infrastructure-absent."
- **Non-zero rows**: Tables exist; proceed with normal diagnostics (queue depth, worker status, etc.)

## Known Occurrence (Oct 31 2026)

36 people records in public.people_people, all with email + occupation, 28 missing phone only. V4 Pro unavailable (-$0.02 balance). msv_queue, holehe_results, thatstheim_results tables all absent from public schema. No enrichment_state column. Pipeline appears decommissioned, not stalled.

## Related

- See enrichment-pipeline-diagnostics SKILL.md for full pipeline health workflow
- Second brain entry "enrichment-people-status-2026-10-31" records this state
- MSV scraping moved to dedicated box per Spencer research 2026-10-17 (social enrich line cancelled)
