# YC Directory Algolia — full verified recipe (Sep 2026)

Free, keyless access to every YC-funded company. Preferred discovery source over HN "Who is
hiring" for the 50–200-employee ICP: `team_size` is a first-class filterable field and the
website URL comes pre-attached (no web-search needed).

## Totals & cadence (verified against live API)
- 6,208 companies total.
- 4 batches/year now (Winter, Spring, Summer, Fall) — was 2/yr until ~2024. ~600–700 new/yr,
  arriving quarterly in cohorts of ~150–250. A monthly cron refresh comfortably catches new
  batches + hiring/team_size changes.
- team_size buckets: NULL 108, 0 131, 1–9 3521, 10–49 1634, 50–200 616, 201–500 122, 501–1000 42, 1000+ 34.
- status: Active 4297, Inactive 1073, Acquired 815, Public 23. isHiring true 1478.

## The API (no auth of our own)
- Endpoint: `POST https://45bwzj1sgc-dsn.algolia.net/1/indexes/YCCompany_production/query`
- App ID: `45BWZJ1SGC`. Index: `YCCompany_production`.
- API key: YC's PUBLIC search-only key, embedded in the live page's own request as a Base64 blob
  in the `x-algolia-api-key` URL param. Capture with Playwright: load
  `https://www.ycombinator.com/companies`, intercept the `...algolia.../queries` response, read
  that param. Store the URL-encoded param; `urllib.parse.unquote` it to get the raw Base64.
- CRITICAL: pass the **Base64 form** as `X-Algolia-API-Key` — do NOT base64-decode it first.
  Decoding produces the "secured key" string; re-sending that returns HTTP 400.

## Pagination — the 1000 cap and the batch-bucketing workaround
- Browse endpoint (`POST /1/indexes/{idx}/browse`) → 403 (search-only key lacks browse perms).
- Search pagination is capped (`paginationLimitedTo`=1000): `page` ≥ 1 returns empty.
- Workaround: enumerate every `batch` via facet (`facets:["batch"], maxValuesPerFacet:200`),
  then fetch each cohort with `filters:'batch:"<name>"'`. 50 cohorts, each <400 → everything.
  Dedupe on `objectID` (a few records may appear in >1 bucket).

## Full field list (per record)
name, slug, website, team_size, batch, status, industry, subindustry, all_locations,
regions, isHiring, one_liner, long_description, tags, top_company, launched_at,
former_names, nonprofit, small_logo_thumb_url.
NO founders / people / team-member field (probed explicitly — returns nothing). Founder names
live only on the individual company pages (ycombinator.com/companies/{slug}), which require a
separate scrape.

## Filters
- numericFilters: `["team_size>=50","team_size<=200"]` (array; ANDed).
- filters (string): `status:Active`, `isHiring:true`, `batch:"Winter 2022"`.
- facetable: batch, status, isHiring. (`stage` exists per-record but is not facet-configured —
  the `facets:["stage"]` query returns `{}`.)

## Storage & script
`yc_companies` table in `ecosystem_central.db` (yc_id PK, all fields + a `raw` JSON backup
column so nothing is ever lost). Puller: `scripts/yc_directory_pull.py` — batch-buckets and
upserts idempotently (ON CONFLICT(yc_id) DO UPDATE).

## Gotchas
- 1 record (PNOĒ, slug `pnoe`) has empty website + `missing.png` logo in YC's own data — a data
  gap, not a bug. Tolerate ≤1 null website in verification; list any gap by name.
- "Winter 2027" and "Unspecified" batches exist (1 company each); don't assume batch names are
  only past years.
- Do NOT pre-filter the pull (e.g. US-only) unless the user asked. Brian wants the FULL dataset
  logged, then filtered at query time.
