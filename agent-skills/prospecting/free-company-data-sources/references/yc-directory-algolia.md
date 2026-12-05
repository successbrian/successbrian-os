# YC Startup Directory — Algolia API

Free, unauthenticated access to ~6,200 YC companies + their founders/jobs/news.

## Access
- Endpoint: `POST https://45bwzj1sgc-dsn.algolia.net/1/indexes/YCCompany_production/query`
- Headers: `X-Algolia-Application-Id: 45BWZJ1SGC`, `X-Algolia-API-Key: <key>`
- Body: `{"query":"","hitsPerPage":N,"numericFilters":[...],"filters":"..."}`

The search-only key is YC's PUBLIC key, embedded in their own frontend JS. To find it:
1. Load `https://www.ycombinator.com/companies` in a headless browser (Playwright) and
   capture the network request to `*.algolia.net/*/queries`.
2. The key is the `x-algolia-api-key` URL query param — a URL-encoded Base64 string.
3. Decode: `urllib.parse.unquote(param)` → the **Base64 secured key**. Pass THAT form as
   the key. Do NOT `base64.b64decode` it further — the decoded string returns HTTP 400.
4. It may rotate — if you get 403 "Invalid Application-ID or API key", re-capture it.

## Enumerating the full index (bypass the 1000-hit cap)
Algolia search pagination is limited (`page 6` returns 0 hits; browse is 403). Bucket by
`batch` instead — 50 cohorts, each <400 companies:
```
facets:["batch"]  ->  all 50 batch names
then for each batch:  {"filters": "batch:\"Winter 2022\"", "hitsPerPage":1000}
```

## Useful filters (numericFilters / filters)
- `team_size>=50 AND team_size<=200` → the 50–200 employee sweet spot (616 companies)
- `status:Active` (4297) / `Inactive` (1073) / `Acquired` (815) / `Public` (23)
- `isHiring:true` (1478)
- `regions:"United States of America"`

## Company record fields (index)
id, name, slug, website, team_size, batch, status, industry, subindustry, all_locations,
regions, isHiring, one_liner, long_description, tags, top_company, launched_at,
former_names, nonprofit, small_logo_thumb_url. **No founders/people in the index.**

## Detail page (founders + jobs + more) — Inertia data-page
The company detail page `https://www.ycombinator.com/companies/{slug}` embeds full JSON in
`<div id="app" data-page="...">` (HTML-escaped). Extract with
`html.unescape(re.search(r'data-page="(.*?)"', raw).group(1))`, then `json.loads`.

`props.company` adds: linkedin_url, twitter_url, fb_url, cb_url (Crunchbase), github_url,
year_founded, city, country, primary_group_partner, and **founders** (array of
`{full_name, title, founder_bio, linkedin_url, twitter_url, has_email, is_active, user_id}`).

`props.jobPostings` = list of `{title, role, prettyRole, location, salaryRange, minExperience}`.
`props.newsItems` = list of `{title, url, date, source}`.

Founders give names + titles + LinkedIn, NOT raw emails (only a `has_email` flag).

## Numbers (as of 2026-09)
6,208 companies total. 616 at 50–200 emp, 5,286 <50, 198 >200, 108 null team_size.
YC runs 4 batches/yr (Winter/Spring/Summer/Fall) since ~2024, ~600–700 new companies/yr,
arriving quarterly.
