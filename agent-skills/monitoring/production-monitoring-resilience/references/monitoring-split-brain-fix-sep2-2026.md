# Monitoring Split-Brain Fix — Sep 2 2026 (canonical feeds + unified view)

Full systems-integration fix that resolved dashboard-truth ≠ DB-truth across three
independent monitoring systems (Lyra, production_tracker, production_reactions).

## Root cause map (what was wrong → what it became)

| System | Was measuring | Correct live source |
|---|---|---|
| Lyra `check_systemd_services` | `vera_enricher` (one-shot, dead) | `hermes-gateway-vera` (persistent gateway) |
| Lyra instance checks | `msv-firefox@1..4` (decommissioned Aug 8) | removed from check loop |
| Lyra service list | missing monolith entirely | added `enrichment-monolith` + `enrichment-worker` |
| production_tracker `collect_oliabo_leads` | `lead_scraper.oliabo_leads` (dormant 40h+) | `people.pipelines WHERE pipeline LIKE 'oliabo_%'` |
| production_tracker `collect_msv_pipeline` | `pipeline_metrics`/`pipeline_throughput` (retired) | `people.people.msv_date` write rate |
| production_tracker `collect_revenue` | `flip_items`/`flip_pipeline_flips` (empty) | `velocity_events` + `flip_pipeline_deals` |
| production_tracker `collect_vera_pipeline` | `pipeline_metrics` (legacy) | `people.tasks WHERE task_type='vera_enrich'` |
| production_reactions `restart_msv_lookup` | `pgrep msv_lookup` (retired) | `pgrep msv_scraper.py` (active scraper) |
| production_reactions `check_oliabo_scrapers` | `lead_scraper.oliabo_leads` | `people.pipelines` |
| production_reactions `check_revenue_pipeline` | hardcoded "graded: 2502, scrapped: 5042" | live `GROUP BY status` on `deal_pipeline` |

## The `public.lead` trap (important correction to an earlier session)

A prior root-cause map claimed the live oliabo feed was `public.lead WHERE pipeline LIKE 'oliabo_%'`.
That is WRONG — `public.lead` has 0 rows in 24h (only 6,447 total, max write Aug 31).
The actually-live feed is `people.pipelines` (28.5k/24h). Lesson: **table existence ≠ liveness.**
Always verify recency before re-pointing a collector:
```sql
SELECT count(*), max(created_at) FROM <candidate>
WHERE <filter> AND created_at > NOW() - INTERVAL '24 hours';
```

## email linkage gotcha

`people.pipelines.email_id` is 100% NULL (0 of 8.2M oliabo rows). Leads-with-email must come
from a join to `people.people.primary_email` via `person_id`:
```sql
SELECT count(*) FROM people.pipelines p
JOIN people.people pp ON p.person_id = pp.id
WHERE p.pipeline LIKE 'oliabo_%' AND pp.primary_email IS NOT NULL
  AND p.created_at > NOW() - INTERVAL '1 hour';
```

## Performance fixes

1. **`count(*)` on 209M-row `people.people` = 3.5 min.** Replaced `people_total` full count
   with `SELECT reltuples::bigint FROM pg_class WHERE oid = 'people.people'::regclass`.
2. **`people.pipelines` (69GB) had no `created_at` index.** Added:
   `CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_pipelines_pipeline_created ON people.pipelines (pipeline, created_at DESC);`
   Concurrent build waits behind long-running enrichment transactions — poll completion
   via `pg_index.indisvalid AND indisready` rather than the shell return.

## New artifacts

- `unified_health_view.py` (in /home/agents/workspace/) — single canonical JSON snapshot
  with sections vera/msv/holehe/oliabo/revenue. Both Lyra and tracker should read from this
  to prevent split-brain. `python3 unified_health_view.py --summary` for human output.
- SBOS goal #1602 "Enrichment Pipeline → Oliabo 30 Signups/Month" — 5 metrics tying
  vera/msv/holehe throughput + oliabo inflow to the 30-signup outcome. Created via
  `/home/agents/workspace/create_sbos_enrichment_goal.sql`.

## Real signal surfaced (not false positives)

After honest metrics:
- `leads_with_email_hour = 0` is REAL: 199 leads/hr link to people, 0 have `primary_email` yet
  (the `connection_enrich` attach step — 452k pending, 0 completed).
- `vera_throughput = 0` is REAL: `vera_enrich` has 0 completions since Sep 1 06:15 despite a
  running `vera_enricher.py` process = "healthy but silent" stall.

## File sync warning

Two copies of the tracker/reactions scripts existed:
- `/home/agents/workspace/` (canonical — `~/.hermes/profiles/altair/scripts/` is a symlink to it)
- `/home/successbrian/.hermes/scripts/` (stale half-finished copy with a wrong `source ILIKE` approach)

Keep both in sync (`cp` after every edit) or the split-brain returns. The cron resolves the
relative script path through the profile `scripts/` symlink → `/home/agents/workspace/`.
