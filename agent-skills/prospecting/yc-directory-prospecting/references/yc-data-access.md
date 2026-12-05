# YC Directory — data access reference

## Algolia API (base company list)
- Endpoint: `https://45bwzj1sgc-dsn.algolia.net/1/indexes/YCCompany_production/query`
- App ID: `45BWZJ1SGC`
- Key: Base64 "secured key" captured from YC's frontend. Pass the Base64 form AS-IS as
  `X-Algolia-API-Key` (do NOT base64-decode it). It is URL-encoded inside the
  `x-algolia-api-key` query param on the live site.
- Company fields returned: `name, slug, website, team_size, batch, status, industry,
  subindustry, industries, all_locations, regions, isHiring, one_liner, long_description,
  tags, top_company, launched_at, former_names, nonprofit, small_logo_thumb_url`.
- **No founders/people field in this index.** Founders are only on detail pages.
- Counts (2026-09): total 6,208. team_size 50-200 = 616, 1-49 = 5,155, 201+ = 198,
  null = 108. status: Active 4,297, Inactive 1,073, Acquired 815, Public 23.
  isHiring true = 1,478.
- `batch` facet has ~50 values (Winter/Spring/Summer/Fall × year, plus "Unspecified").
  Each cohort is <400 companies → bucket by batch to bypass the 1,000 pagination cap.
- Filter syntax for batch (values contain spaces): `filters: 'batch:"Winter 2022"'`.

## Detail page (Inertia data-page)
- URL: `https://www.ycombinator.com/companies/{slug}`
- Parse: regex `data-page="(.*?)"`, `html.unescape()`, `json.loads()` → `props`.
- `props.company` fields: `id, slug, name, batch, batch_name, team_size, location, city,
  country, linkedin_url, twitter_url, fb_url, cb_url` (Crunchbase), `github_url,
  year_founded, ycdc_status, primary_group_partner, founders[]`.
- `founders[]` object: `user_id, is_active, founder_bio, full_name, title, avatar_thumb_url,
  twitter_url, linkedin_url, has_email, latest_yc_company`.
- `props.jobPostings[]`: `id, title, url, applyUrl, location, type, role, prettyRole,
  roleSpecificType, salaryRange, equityRange, minExperience`.
- `props.newsItems[]`: `title, url, date, source`.
- NOTE: jobPosting `applyUrl`s all route through `workatastartup.com` — not the company ATS.

## ATS JSON endpoints (reliable 200/404 semantics)
- Greenhouse: `https://boards-api.greenhouse.io/v1/boards/{token}/jobs` → 200 + `"jobs"` = exists, else 404
- Lever: `https://api.lever.co/v0/postings/{token}?mode=json` → 200 JSON array = exists, else `{"ok":false}`
- Ashby: `https://api.ashbyhq.com/posting-api/job-board/{token}` → 200 + `"jobs"` = exists, else 404
- (HTML pages like `jobs.ashbyhq.com/{token}` return 200 for everything — never use them for detection.)

## DB tables (ecosystem_central.db)
- `yc_companies` (base; has first_seen/fetched_at for new-company detection)
- `yc_company_details` (linkedin/twitter/crunchbase/github, year_founded, city, country)
- `yc_founders` (full_name, title, linkedin_url, has_email)
- `yc_job_postings` (title, role, pretty_role, location, salary, experience)
- `yc_news` (title, url, date, source)
- `yc_recruiting` (ats_type, ats_url)
- `yc_hackernews_mentions` (mention_count, top_title, top_url, top_points)
- `yc_peers` view — similar companies by shared `subindustry`.

## Verification pattern
Write an ad-hoc script under /tmp with a `hermes-verify-` prefix, import the module's
functions, assert on known-good and known-fake inputs (e.g. `detect_ats("stripe")=="greenhouse"`,
`detect_ats("thiscompanydoesnotexist12345") is None`), print PASS/FAIL, exit 1 on failure,
then `rm` the temp file. This caught two real bugs: the HTML-ATS false positives and the
"Account Executive"→OTHER categorization miss.
