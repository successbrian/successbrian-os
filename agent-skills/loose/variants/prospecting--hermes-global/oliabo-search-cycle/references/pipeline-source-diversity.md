# Pipeline Source Diversity — Health Signal Reference

The `source_sample` pipeline query (`SELECT source, COUNT(*) FROM people JOIN pipelines WHERE ... LIMIT 5`) reveals where pipeline contacts originate. Source diversity is a **pipeline maturity signal** — single-source pipelines are fragile and incomplete; multi-source pipelines have broader coverage.

## Interpretation Matrix

| Source Count | Label | Interpretation | Example |
|:------------:|-------|---------------|---------|
| 1 | **Single source** | Early-stage seed (NPI bulk import). All contacts from one channel. Likely incomplete demographics. | `npi_nashville_Physician Assistant, Medical` = 1000/1000 |
| 2-3 | **Emerging diversity** | Pipeline is receiving incremental additions. Web scrapers or manual lists have started flowing. | `npi_bulk` + `searxng_nashville_cron` |
| 4+ | **Healthy multi-source** | Pipeline being enriched from multiple independent discovery channels. Best coverage profile. | `oliabo`, `searxng_cron`, `tennessean`, `linkedin`, `searxng_page_visit` |

## Common Source Types

| Source Pattern | Channel | Typical Volume | Typical Quality |
|----------------|---------|:--------------:|:---------------:|
| `npi_<city>_<specialty>` | National Provider Identifier (NPI) DB dump | Bulk (100K+) | Low — unverified addresses, no email |
| `searxng_<city>_cron` | Automated web search / scraper | Moderate (10-50K) | Medium — web-scraped, may have email |
| `<local_news>` (e.g. `nashville_tennessean`) | Local news citation mining | Small (1-5K) | High — recently referenced individuals |
| `linkedin` | LinkedIn profile scraping | Small (1-10K) | High — professional roles verified |
| `searxng_page_visit` | Targeted page-level scraping | Small (1-5K) | Medium-high — from specific event/sponsor pages |
| `oliabo` | Manual/vetted additions | Variable | High — hand-curated or cross-referenced |
| `eventbrite_<event>` | Eventbrite attendee/host lists | Small (100-1K) | High — event-attending individuals |

## Cycle-Over-Cycle Trend

Track the source count across cycles as a pipeline health indicator:

```
Cycle 02: npi_nashville_PA, Medical        → 1 source  (single, fragile)
Cycle 50: npi + searxng_cron + tennessean  → 3 sources (emerging)
Cycle 90: oliabo + searxng + tennessean + 
          linkedin + searxng_page_visit     → 5 sources (healthy, mature)
```

A pipeline stuck at 1 source for >10 cycles indicates only the bulk seed is present. Investigate why supplementary scrapers aren't producing.

## When Diversity Drops

If source diversity drops (e.g. from 5 sources to 2), check:
- Did a scraper fail? (`lead_scraper.oliabo_leads` has `city` column — verify the city count)
- Was the pipeline reseeded/rebuilt? (bulk seeds overwrite, scrapers add incrementally)
- Is the `source_sample` query hitting a different part of the pipeline? (LIMIT 1000 can skew sampling)

## Relationship to Other Metrics

| Metric | Healthy | Flag | 
|--------|---------|------|
| Source diversity | 4+ sources | <3 sources for 5+ consecutive cycles |
| Pipeline total | Growing steadily | Static or shrinking |
| Enrichment progress | ≥10% enriched | 0% for 10+ cycles |
| Geography coverage | <90% missing city/state | >95% missing for 20+ cycles |

A multi-source pipeline with >95% missing geography means sources aren't providing location data — enrichment is the bottleneck, not discovery.
