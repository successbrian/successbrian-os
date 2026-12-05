# Goal Metrics Engine — Output-Based Monitoring

**File:** `/home/unified_people_pipeline/pipeline/goal_metrics.py`
**Activated:** Jul 31, 2026

## Overview

Measures actual pipeline output against KPI thresholds. Answers "is it producing?" not "is it running?".

Every pipeline component has thresholds defined in `public.system_kpis` (29 entries across 16 components). Each cycle, the engine queries the real databases and scores throughput against thresholds.

## Measured Components

| Component | Metric | Current (Jul 31) | Threshold |
|-----------|--------|-------------------|-----------|
| Vera enricher | throughput | 723/hr | 100/hr ✅ |
| SearXNG worker | throughput | 281/hr | 200/hr ✅ |
| MSV scraper | throughput | 611/hr | 500/hr ✅ |
| Holehe social | throughput | 0/hr | 5/hr 🔴 |
| People enricher | throughput | 0/hr | 25/hr 🔴 |
| ThatsThem | throughput | 0/hr | 15/hr 🔴 |
| Maigret | throughput | 0/hr | 5/hr 🔴 |

## How It Works

1. `measure_pipeline_throughput()` — queries `people.people` and `people.tasks` for real counts
2. `check_kpi()` — compares current value against good/warn/critical thresholds from `public.system_kpis`
3. Results feed into `public.pipeline_metrics` table
4. KPI issues flagged as `[KPI]` and routed through Lyra's issue classification

## Critical Lesson: Measure the Right Table

MSV throughput was initially measured from `people.tasks` (18/hr) but the Chromium scrapers write directly to `people.people` (611/hr). Always verify which table the scraper actually writes to before defining the measurement query.

## Integration

Called by Lyra on odd cycles (pipeline health deep dive). KPI issues are routed through the same classification and routing system as systemd/process issues.
