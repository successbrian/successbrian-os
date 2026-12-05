# YC Combinator Directory — Algolia API (free, filterable company source)

The single best free source for the 50–200-employee ICP. Replaces both the "too big"
HN problem AND the "web-search the name" step: every record carries website + team_size +
location + industry + hiring status directly, no search required.

## How to access (the key)

YC's directory (`ycombinator.com/companies`) is a Vite/Inertia SPA that calls Algolia
client-side. The search key is embedded in YC's own frontend request as a **Base64-encoded
"secured API key"** — capture it from the network request (Playwright response listener,
or DevTools), then replay it AS-IS (the raw Base64, NOT base64-decoded).

- Endpoint: `https://45bwzj1sgc-dsn.algolia.net/1/indexes/YCCompany_production/query`
- Headers: `X-Algolia-Application-Id: 45BWZJ1SGC`, `X-Algolia-API-Key: <raw Base64 key>`
- Body: `{"query":"","hitsPerPage":N,"numericFilters":[...],"filters":"..."}`

Pitfall: do NOT base64-decode the key before use — Algolia wants the Base64 form. Decoding
it to hex+params produces a 400 "Bad Request".

The app ID (45BWZJ1SGC) is stable; the key is a per-deploy secured key. If the key goes
stale, re-capture it from a live `ycombinator.com/companies` request.

## Verified counts (Sep 2026)

- Total companies: **6,208**
- team_size 50–200 (ICP): **616**
- 50–200 + Active: 463
- 50–200 + Active + Hiring: 218
- 50–200 + Active + Hiring + US: **161**  ← exact ICP slice
- Status: Active 4,297 / Inactive 1,073 / Acquired 815 / Public 23
- isHiring: true 1,478 / false 4,730

## Field list (company-level — NO people names)

`name, slug, website (direct URL), team_size (employee count), batch (cohort/age),
status (Active/Inactive/Acquired/Public), industry, subindustry, industries, regions,
all_locations, isHiring (bool), one_liner, long_description, tags, top_company,
launched_at (unix ts), former_names, nonprofit, small_logo_thumb_url`

## Filters

- Employee count: `numericFilters: ["team_size>=50","team_size<=200"]`
- US only: `filters: 'regions:"United States of America"'`
- Combine: `filters: 'status:Active AND isHiring:true AND regions:"United States of America"'`

## Important: NO founder/people field

The index is company-level only — there is no `founders` / `team` / `people` field
(probed and confirmed absent). Founder names live on the individual company pages
(`ycombinator.com/companies/{slug}`), which is a SEPARATE scrape, not available via this API.

## Layering (what YC gives vs what it doesn't)

YC Algolia = *who + where* (161 US companies, 50–200 emp, hiring, with website/headcount/
location/industry). It does NOT give the AI-need signal or people names. Still need:
1. ATS harvester (see references/ats-harvesting.md) → open positions → ops-pain score.
2. Founder/leadership names → scrape company detail pages (separate step).
