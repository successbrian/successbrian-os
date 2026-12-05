# Cycle C114 — Jul 13, 2026, ~23:30 UTC

## Summary
C114 discovered **365 new Nashville metro leads** from 8 fresh NPI taxonomy categories previously not crawled.

## Pipeline State

| Metric | Value | vs C113 |
|--------|:-----:|:-------:|
| Pipeline Table | **421,491** | **+365** |
| Status | 100% suspect | → |
| Email-verified | **83,439** | **+2** |
| Sent (`email_tracking`) | **25,413** | **+900** |
| Scraper (`ecosystem_central`) | **4,148** | **+1** |
| Hub Fleet | (unreachable via cron-mode) | — |
| Agent Status | active | — |
| Events in DB | **0 upcoming** | Unchanged (gap persists, **16 cycles**) |

## Discovery: 8 Fresh NPI Taxonomy Categories

Discovered that 10 new NPI taxonomy descriptions for Nashville had not been crawled. Crawled 8 with positive yields:

| Taxonomy | New Leads | Description |
|----------|:---------:|-------------|
| Athletic Trainer | +158 | Sports medicine, exercise professionals |
| Community Health Worker | +62 | Community wellness workers |
| Speech-Language Pathologist | +82 | Rehab therapy |
| Music Therapist | +19 | Music therapy |
| Health Educator | +7 | Health education |
| Art Therapist | +2 | Art therapy |
| Dance Therapist | +1 | Dance therapy |
| Respiratory Therapist | +2 | Respiratory therapy |
| Counselor | +32 | Mental health counselors (capped at 2000) |
| **Total** | **+365** | |

**Also checked but zero yield:** Naturopath (both in DB), Exercise Physiologist (0), Hypnotherapist (0), Recreational Therapist (0).

## How It Was Done

Used NPI Registry API with single-taxonomy Python scripts (capped at 2000 providers). Metro-filtered to ~35 Nashville-area cities. Inserted via psycopg2 with dedup against existing npi_nashville source entries, then linked to oliabo_nashville pipeline.

## Key Findings

1. **Counselor taxonomy is massive** (~70K+ state-wide, 1790 metro from first 2000). Only 32 new to pipeline — most already existed under other sources.
2. **npi_nashville source grew from 14,812 to 16,677** (+1,865 people.people entries, +365 pipeline-linked).
3. **Pipeline saturation:** Most NPI categories have diminishing returns. Athletic Trainer (158) and Community Health Worker (62) were the biggest fresh yields.
4. **Event gap persists at 16 cycles.** Fibroid Awareness (Jul 18) and Oasis Expo #1 (Jul 18-19) are 5 days out with zero DB entries.

## Data Sourced

- All inserted with: `source='npi_nashville'`, `lead_score=55`, `last_processed_by='nashville_search'`
- Tags: `["pipeline:oliabo_nashville", "geo:nashville_25mi", "source:npi"]`
- `extra_data->>'source_detail' = 'npi_crawl_c114'`
