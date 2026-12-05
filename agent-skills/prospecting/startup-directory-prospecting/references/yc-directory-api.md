# YC Directory API — exact reference

## Algolia (company list)
- App ID: `45BWZJ1SGC`
- Index: `YCCompany_production`
- Endpoint: `https://45bwzj1sgc-dsn.algolia.net/1/indexes/YCCompany_production/query`
- Auth headers: `X-Algolia-Application-Id: 45BWZJ1SGC` + `X-Algolia-API-Key: <secured key>`

### The secured key (public, from YC's own frontend JS)
Captured 2026-09-09 from network traffic on ycombinator.com/companies. Pass the
Base64 form directly as `X-Algolia-API-Key` (do NOT base64-decode it).

URL-encoded Base64 param value:
```
NzllNTY5MzJiZGM2OTY2ZTQwMDEzOTNhYWZiZGRjODlhYzVkNjBmOGRjNzJiMWM4ZTU0ZDlhYTZjOTJiMjlhMWFuYWx5dGljc1RhZ3M9eWNkYyZyZXN0cmljdEluZGljZXM9WUNDb21wYW55X3Byb2R1Y3Rpb24lMkNZQ0NvbXBhbnlfQnlfTGF1bmNoX0RhdGVfcHJvZHVjdGlvbiZ0YWdGaWx0ZXJzPSU1QiUyMnljZGNfcHVibGljJTIyJTVE
```
Usage: `urllib.parse.unquote(<above>)` → the raw Base64 string → use as the key.

If requests return 403 "Invalid Application-ID or API key", the key rotated.
Re-capture: load ycombinator.com/companies in headless Chromium, intercept the
request to `*.algolia.net/*/queries`, read the `x-algolia-api-key` query param.

### Query patterns
- Total + one record: `{"query":"","hitsPerPage":1}`
- Team-size band: `{"numericFilters":["team_size>=50","team_size<=200"]}`
- Facets: `{"facets":["batch","status","isHiring"],"maxValuesPerFacet":100}`
- Batch bucket (paginate past 1000): `{"filters":"batch:\"Winter 2022\""}`

## Company record fields (Algolia index)
`id, name, slug, website, team_size, batch, status, industry, subindustry,
industries, all_locations, regions, isHiring, one_liner, long_description,
tags, top_company, launched_at, former_names, nonprofit, small_logo_thumb_url`
— plus `_highlightResult` (noise). **No `founders` field.**

Counts (Sep 2026): total 6,208. team_size: NULL 108, 0/unset 131, 1–9 3,521,
10–49 1,634, 50–200 616, 201–500 122, 501–1000 42, 1000+ 34.
status: Active 4,297 / Inactive 1,073 / Acquired 815 / Public 23.
isHiring true 1,478.

## Detail page (founders + jobs + social) — per company
URL `https://www.ycombinator.com/companies/{slug}`. The page embeds an Inertia
`data-page="..."` attribute (HTML-escaped). Parse: `html.unescape` the attr, then
`json.loads`, then `props`.

`props.company` extra fields beyond the index:
- `founders[]` → `user_id, is_active, founder_bio, full_name, title,
  avatar_thumb_url, twitter_url, linkedin_url, has_email, latest_yc_company`
- `linkedin_url, twitter_url, fb_url, cb_url (crunchbase), github_url`
- `year_founded, city, country, location, primary_group_partner, ycdc_status`

`props.jobPostings[]` → `id, title, url, applyUrl, location, type, role,
roleSpecificType, prettyRole, salaryRange, equityRange, minExperience`
`props.newsItems[]` → `title, url, date, source`
`props.jobsUrl` → e.g. workatastartup link.

## Notes
- 50 batch values (Summer 2005 … Fall 2026 / Winter 2027), sum to exactly 6,208.
- YC runs 4 batches/year now (Winter/Spring/Summer/Fall) — ~150–250 each, ~600–700/yr.
- Avatar URLs are S3 signed links that expire (~1h) — cosmetic only.
- `PNOĒ` (slug `pnoe`) is the one company with an empty `website` in YC's data.
