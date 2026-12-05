# ecosystem_central.lead_scraper.oliabo_leads — Schema & Query Patterns

**Complement to `references/unified-schema.md`** (which covers `people_unified`).

The scraper table is the raw staging area for phone-verified and web-scraped leads discovered by city scouts. It feeds into `people_unified` after enrichment via the MSV/Vera pipeline.

## Schema (16 columns)

```sql
id                INTEGER  PK  — auto-increment
city              VARCHAR(50)   — raw scraped city (may differ from location_city)
full_name         VARCHAR(255)  — person's name
email             VARCHAR(255)  — discovered email (may be null)
phone             VARCHAR(50)   — discovered phone number (may be null)
location_city     VARCHAR(100)  — parsed/normalized city
location_state    VARCHAR(50)   — parsed/normalized state (NOT "state" column)
source            VARCHAR(255)  — provenance (e.g. "npi_chicago_chiropractor", "eventbrite_...")
source_url        TEXT          — where the lead was discovered
notes             TEXT          — free-text notes
search_keywords   TEXT          — the search terms that found this lead
status            VARCHAR(50)   — 'new' | 'pending' | 'processed' (default: 'new')
quality_score     INTEGER       — numeric quality rating (nullable)
metadata          JSONB         — flexible extras (e.g. {"provider_type": "DC", "npi": "123..."})
created_at        TIMESTAMP     — insert time (default: now())
last_processed_by TEXT          — agent ID that last touched this lead
```

## Key Differences from `people_unified.people`

| Aspect | scraper table (`oliabo_leads`) | normalized (`people.people`) |
|--------|-------------------------------|------------------------------|
| State column | `location_state` | `state` |
| City column | `city` + `location_city` (may diverge) | `city` |
| Email | nullable, holehe NOT pre-run | linked via `people.emails` table with `holehe_status` |
| Lead scoring | `quality_score` (raw, nullable) | `lead_score` (0-99, computed) |
| Pipeline membership | none (raw staging) | `people.pipelines` join |
| Enrichment status | `status` (new/pending/processed) | `msv_date`, `maigret_date`, `searxng_date` per tool |

## Querying Patterns

### Count Chicago/IL leads
```sql
-- location_state is the authoritative geography column
SELECT COUNT(*) FROM lead_scraper.oliabo_leads
WHERE location_state ILIKE '%IL%';

-- city column also works but may miss records where only location_city is set
SELECT COUNT(*) FROM lead_scraper.oliabo_leads
WHERE city ILIKE '%Chicago%' OR location_city ILIKE '%Chicago%';
```

### Source diversity
```sql
SELECT COUNT(DISTINCT source) FROM lead_scraper.oliabo_leads
WHERE location_state ILIKE '%IL%';
-- Healthy: 4+ distinct sources. 171 sources observed for Chicago (Jul 12).
```

### Status breakdown
```sql
SELECT status, COUNT(*) FROM lead_scraper.oliabo_leads
WHERE location_state ILIKE '%IL%'
GROUP BY status ORDER BY status;
-- Typical: vast majority 'new', some 'pending' awaiting enrichment.
```

### Find unenriched leads ready for pipeline
```sql
SELECT id, full_name, email, phone, source
FROM lead_scraper.oliabo_leads
WHERE location_state ILIKE '%IL%'
  AND status = 'new'
  AND email IS NOT NULL
ORDER BY created_at DESC
LIMIT 100;
```

### Most productive sources (top NPI categories, etc.)
```sql
SELECT source, COUNT(*) as cnt
FROM lead_scraper.oliabo_leads
WHERE location_state ILIKE '%IL%'
GROUP BY source
ORDER BY cnt DESC
LIMIT 20;
```

## Pitfalls

- **No `state` column** — the geography column is `location_state`. Queries using `WHERE state = 'IL'` will fail with "column does not exist".
- **No `metro_area` column** — metro grouping must be inferred from `location_state` and `city`/`location_city`.
- **`city` vs `location_city` divergence** — the raw `city` column may contain misspellings or venue names from web scraping; `location_city` is the parsed/normalized version. Use `ILIKE` on both for coverage:
  ```sql
  WHERE city ILIKE '%Chicago%' OR location_city ILIKE '%Chicago%'
  ```
- **Email is not holehe-verified** — unlike `people.emails`, the scraper table's `email` column is raw scraped data. It may be outdated, wrong, or nonexistent. Enrichment via the MSV pipeline handles holehe validation.
- **Pipeline count vs scraper count divergence** — `people.pipelines` can have 360K entries (bulk-seeded from geography) while the scraper table has 10K (discovery-scraped). These serve different purposes and are not expected to match. See the Dual-Database pitfall in **lead-campaign-management SKILL.md**.
- **Source diversity can grow rapidly** — Chicago grew from 72 to 171 sources as church directory crawls, NPI suburb gap-fills, and event scrapers added. A single cycle with a large source jump is a healthy signal, not an error.
- **Sent-count gap between pipeline and scraper** — `people.email_tracking` only captures sends tied to `people.pipelines`. The scraper table may feed into a separate send path (60,980 total sent vs 3,126 pipeline-tracked). When auditing sent volumes, check BOTH numbers and note the gap — it indicates which sending pipeline the counts came from.
