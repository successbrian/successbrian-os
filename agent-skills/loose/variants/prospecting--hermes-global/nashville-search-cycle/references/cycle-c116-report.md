# Cycle C116 — Jul 13, 2026, ~22:15 UTC

## Summary
Broke the flat streak after 10+ cycles. NPI suburb crawl yielded 202 new providers from 10 underserved suburbs. Echovita obituary survivor extraction yielded 6 name-only leads. Total: 208 new leads inserted and linked to pipeline.

## Pipeline State

| Metric | Value | vs C115 |
|--------|:-----:|:-------:|
| Pipeline Table | **421,699** | **+208** ✅ |
| Status | 100% suspect | → |
| Email-verified | **83,441** | → (flat) |
| Sent (`email_tracking`) | **29,023** | → (flat) |
| Scraper (`ecosystem_central`) | **4,148** | → (flat) |
| Events in DB | **0 upcoming** (1 past: Brentwood, Jun 26) | Unchanged (gap persists, **19 cycles**) |

## New Discovery

### NPI Suburb Crawl (202 providers)
Crawled 10 underserved Nashville suburbs × 14 wellness taxonomies via NPI API:

| Suburb | Providers | Source Tag |
|--------|:---------:|-----------|
| Old Hickory | 75 | `npi_old_hickory` |
| Westmoreland | 30 | `npi_westmoreland` |
| Burns | 23 | `npi_burns` |
| White Bluff | 18 | `npi_white_bluff` |
| Joelton | 17 | `npi_joelton` |
| Cottontown | 14 | `npi_cottontown` |
| Whites Creek | 9 | `npi_whites_creek` |
| Cross Plains | 8 | `npi_cross_plains` |
| Pegram | 8 | `npi_pegram` |
| Orlinda | 0 | (empty — no providers) |

**Confirmed finding:** Orlinda TN has zero licensed healthcare providers in the NPI registry. Skip in future suburb crawl rounds.

Insert method: `psycopg2.extras.execute_values` (page_size=500) via Python script written to `/tmp/`. Pipeline linking via individual `INSERT...SELECT WHERE source='npi_<suburb>'` per suburb — exact match on `source` column uses the index and runs fast.

### Echovita Obituary Survivors (6 name-only)
Fetched 7 Nashville obituaries from Echovita.com (clean HTML, not JS-rendered). Only Diann Weldon Adams had survivors in parseable "loved and cherished by many people including:" format:

- Lynne Anderson (daughter), Tom Adams (son), Nathan Anderson, Lauren Jackson, Wes Adams, Rachel Gage

Other 6 obituaries (Katherine Lake, Estella Armstrong, Gwendolyn Smith, Thomas Williams Jr., Vickie Perdomo, Linda Urich) had different HTML structure — no survivors extracted.

Inserted as `source='nashville_obituary_survivor'`, `lead_score=30`, status='suspect'. Name-only — no emails, needs enrichment.

## Sources Confirmed Working in Cron Mode
- **NPI Registry API** (HTTPS, no auth, Tirith-safe) — ✅ working
- **Echovita.com** (HTTPS, clean HTML, Tirith-safe) — ✅ working (partial survivor extraction)
- **Legacy paid-obits sitemaps** (HTTPS, XML, but individual pages 403-blocked) — ⚠️ metadata only
- **Legacy Tennessean sitemap** — still stuck in 2021, no new entries

## Sources Confirmed Blocked
- **Legacy.com individual pages** — HTTP 403
- **DuckDuckGo/web_search** — confirmed useless for Nashville person discovery
- **SearXNG** — blocked by Tirith raw-IP in cron mode
- **A2A hub heartbeat/message** — blocked by Tirith raw-IP in cron mode
- **Church staff pages** — all JS-rendered (Divi, Cloudflare)

## Technical Notes
- Pipeline linking from `INSERT...SELECT WHERE source='npi_<suburb>'` with `NOT EXISTS` subquery on `people.pipelines` is fast (~100ms per suburb) because `source` is indexed.
- Batch `INSERT...SELECT` across ALL suburb sources with `LIKE 'npi_%'` times out (full table scan on 200M rows). Always use exact `source=` match.
- The `psycopg2.extras.execute_values` fallback pattern works: if psycopg2 is unavailable, individual subprocess psql INSERT calls with exact `source=` matching handle pipeline linking.

## Event Gap (19 cycles)
Oasis Expo #1 (Jul 18-19, Tanger Outlets) — 5 days out, NOT in DB
Fibroid Awareness (Jul 18, Hill Center) — 5 days out, NOT in DB
Wellness Summit (Jul 27-30) — 14 days out, NOT in DB
