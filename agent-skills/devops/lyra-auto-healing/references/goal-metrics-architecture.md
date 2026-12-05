# Goal Metrics Architecture — Output-Based Monitoring

Built Jul 31, 2026. Measures every deployed system against defined KPIs, not just "is it running?"

## Tables

### pipeline_metrics (ecosystem_central)
Per-component throughput measurements with KPI status.

| Column | Type | Purpose |
|--------|------|---------|
| component | TEXT | e.g., 'vera_enricher', 'msv_scraper' |
| metric_name | TEXT | 'throughput', 'backlog', 'hit_rate' |
| metric_value | BIGINT | Raw count |
| metric_unit | TEXT | 'tasks/hr', 'lookups/hr', 'percent' |
| kpi_status | TEXT | 'good', 'warn', 'critical' |
| measured_at | TIMESTAMPTZ | When measured |

### system_kpis (ecosystem_central)
Threshold definitions per component. 29 KPIs defined across all pipeline components.

Key thresholds:
- vera_enricher/throughput: good≥100, warn≥50, critical≥10 tasks/hr
- searxng_worker/throughput: good≥200, warn≥100, critical≥25 searches/hr
- msv_scraper/throughput: good≥500, warn≥250, critical≥50 lookups/hr
- msv_scraper/hit_rate: good≥50%, warn≥30%, critical≥15%
- holehe_social_finder/throughput: good≥50, warn≥25, critical≥5 profiles/hr
- people_enricher/throughput: good≥200, warn≥100, critical≥25 enrichments/hr

### quality_metrics (ecosystem_central)
Output quality — pass rates, completeness. Not just "did it run" but "was it good?"

### goal_metrics (ecosystem_central)
Maps goals to measurable KPIs with target values and attainment tracking.

## Engine

`/home/unified_people_pipeline/pipeline/goal_metrics.py`

- `measure_all()` — runs all pipeline queries, populates counters, checks KPIs
- `check_kpi(component, kpi_name, value)` — checks against thresholds, returns status
- `measure_pipeline_throughput()` — queries people.tasks for completion counts
- Integrated into Lyra's odd-cycle pipeline health check

## Integration with Lyra

On odd cycles (pipeline health deep dive):
1. `goal_metrics.measure_all()` runs
2. KPI issues are tagged with `[KPI]` prefix and fed into `issues_found`
3. Router classifies KPI issues into: `pipeline_zero_output`, `kpi_critical`, `kpi_warning`
4. Routed to altair (infrastructure fixer) with critical/important priority

## Stalled Components (discovered Jul 31)

Four components producing ZERO output:
- holehe_social_finder: 0 profiles/hr
- people_enricher: 0 enrichments/hr
- thatsthem_scraper: 0 lookups/hr
- maigret_enricher: 0 profiles/hr

MSV scraper at 18/hr (critical: ≤50 threshold)
Vera backlog at 245K+ pending tasks

## Pitfalls

- Old `pipeline_counters` table owned by `memory_writer` — has wrong schema (counter_name/counter_value). Created new `pipeline_metrics` table instead.
- `check_kpi` treats most metrics as "higher is better" except: usage_pct, slow_queries, response_time, message_latency, error_rate
- KPI issues are prefixed `[KPI]` so the router can classify them before generic patterns match
