---
name: legacy-guestbook-api
description: "Scrape Legacy.com obituary guestbooks for tribute writers' names/locations — open, unauthenticated JSON API. Every condolence poster is a living lead (family, friends, neighbors)."
version: 1.0.0
author: Oliabo Edina Agent / SuccessBrianOS
---

# Legacy.com Guestbook API — Tribute Writer Scraper

## Discovery

Legacy.com obituary pages have a **completely open, unauthenticated JSON API** that returns every condolence/tribute writer's name, city, and state.

**Endpoint:**
```
GET https://www.legacy.com/api/_frontend/v3/guestbooks/{GBID}?limit={n}&offset={n}
```

**No auth required. No rate limiting detected.**

## How to Get the GBID

The GBID (Guestbook ID, same as PersonID) is embedded in every obituary page's JavaScript:

```html
<script>dataLayerLeg.push({'GBID': '211587433'});</script>
```

Extract via regex: `GBID':\s*'(\d+)'`

## API Response Structure

```json
{
  "id": 211587433,
  "totalCondolencesCount": 45,
  "totalPageCount": 5,
  "condolences": [
    [
      {
        "id": 192417836,
        "condolenceId": 192417836,
        "name": {
          "firstName": "Jane",
          "lastName": "Doe"
        },
        "message": "So sorry for your loss...",
        "city": "Edina",
        "state": {"code": "MN", "name": "Minnesota"},
        "date": "06/11/2026",
        "datetime": "2026-06-11T00:00:00.000Z",
        "relationship": "Friend"
      }
    ]
  ]
}
```

**Key fields:**
- `name.firstName` / `name.lastName` — real names of tribute writers
- `city` / `state` — location of the poster
- `message` — full condolence text
- `date` / `datetime` — when posted
- `relationship` — sometimes "Friend", "Family", "Coworker", etc.

**Pagination:** Use `limit` (max 50) and `offset` parameters. Check `totalPageCount` and `totalCondolencesCount`.

## Pipeline Integration

Every obituary in `lead_scraper.obituary_raw` has a URL. The GBID needs to be extracted from each obituary page by either:
1. **Fetching the page HTML** and extracting `GBID` from `dataLayerLeg`
2. **Inferring from URL pattern** — some obituaries have the PersonID in the `id=` query param

Once GBID is known, call the API to get all tribute writers. Insert each writer as a new lead.

### DB Insert Pattern (⚠️ Must Follow Exactly)

```sql
INSERT INTO lead_scraper.oliabo_leads
    (full_name, source, city, location_city, location_state, person_uuid, metadata, status, notes)
VALUES
    ('Jane Doe', 'legacy_guestbook',
     'Edina', 'Edina', 'MN',
     NULL,  -- ⚠️ CRITICAL: Must set NULL explicitly, NOT the default gen_random_uuid()
     '{"gbid": "211587433", "relationship": "Friend", "source_url": "https://..."}'::jsonb,
     'new',
     'Guestbook tribute writer for obituary')
```

**⚠️ CRITICAL GOTCHAS (from hard-won debugging June 11, 2026):**

1. **`city` is NOT NULL** — Always include a city value. There's also `location_city`/`location_state` (nullable), but the bare `city` column is required. Set both `city` and `location_city` to the same value.
2. **`person_uuid` MUST be NULL** — The column default is `gen_random_uuid()`, which generates a UUID that doesn't exist in `lead_scraper.people`. This triggers a `ForeignKeyViolation` because of the `fk_oliabo_leads_person` constraint. Always write `NULL` explicitly.
3. **No `state` column** — The location state field is named `location_state` (nullable). There's no bare `state` column.
4. **`ON CONFLICT DO NOTHING`** — Works fine even without a unique constraint. Won't error but also won't deduplicate — use application-level dedup.
5. **`obituary_raw` has a unique constraint on `url`** — Use `ON CONFLICT (url) DO NOTHING` for safe dedup.

### Common Error: city NOT NULL violation
```
null value in column "city" of relation "oliabo_leads" violates not-null constraint
```
Fix: Always provide `'Edina'` or the tribute writer's location as the `city` value.

### Common Error: person_uuid FK violation
```
insert or update on table "oliabo_leads" violates foreign key constraint "fk_oliabo_leads_person"
Key (person_uuid)=(cead2aea-...) is not present in table "people".
```
Fix: Explicitly set `person_uuid = NULL` in every INSERT.

- Source: `legacy_guestbook`
- Relationship: inferred from writer's message context
- Location: city/state from API response

## Estimated Volume

- Average obituary: 3-15 tribute writers
- Current DB: 10,924 obituaries → potentially 30K-160K living contacts
- Adding 5,000 obits/day × 5 tribute writers = 25,000 new living leads/day

**Nationwide scope:** Do not limit guestbook processing by geography. Every obituary in the DB, regardless of state, can yield tribute writers anywhere in the country. MSV enrichment and city-tagger handle geographic filtering downstream. Scrape nationwide, filter later.

## Priorities for Processing

Process obituaries from OLDEST first. Fresh obituaries (published in last 2 days) almost never have condolence entries — family hasn't had time to post yet. Sort by `death_date ASC NULLS LAST` to hit obituaries weeks/months old that have accumulated tribute writers.

## Known Issues

- Some obituaries have 0 condolence entries (closed guestbook)
- Guestbook can be closed/archived (`guestBookIsClosed: true`)
- Some GBIDs may not match (edge case — test before production)
- No rate limiting observed but use polite delays (100ms between calls)
- **Fresh obituaries yield zero tributes.** Our paid-obits-from-last-2-days sitemaps produce obituaries too new for condolences. Real yield comes from older obituaries — backfill historical data (Frazer CMS funeral home sitemaps, Legacy by-name index) to get meaningful tribute-writer volume.
- **The obituary_raw table has a UNIQUE constraint on `url`** — Use `ON CONFLICT (url) DO NOTHING` for safe dedup when inserting.
- **`legacy_paid_sitemap` and newspaper sitemaps share the same data** — Both contain identical URLs. Don't double-scrape.

## Verification

Tested and confirmed working June 11, 2026:
- Obituary: Katherine Williamson (id=61666822, GBID=211587433) — 1 condolence
- Obituary: Gilbert Abrams (id=61666251, GBID=211587083) — 0 condolences
