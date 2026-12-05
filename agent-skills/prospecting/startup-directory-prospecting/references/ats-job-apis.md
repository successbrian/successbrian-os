# Greenhouse & Lever ATS — free job APIs

Free JSON, no keys. Give structured open positions + department breakdown —
the ops-pain signal (who is drowning in manual work).

## Greenhouse
- Jobs (title + location): `https://boards-api.greenhouse.io/v1/boards/{token}/jobs`
- Departments (dept → jobs, the signal): `https://boards-api.greenhouse.io/v1/boards/{token}/departments`
  Returns `departments[]` with `name` and `jobs[]` (each job has `title`,
  `location.name`, `updated_at`). e.g. Intercom → 119 jobs across 25 depts
  (19 Engineering + 15 "AI Group" vs 18 Customer Success + 5 Support).

## Lever
- `https://api.lever.co/v0/postings/{token}?mode=json`
  Returns a list; each posting has `text` (title) and `categories`
  (`department`, `team`, `location`, `commitment`, `allLocations`).

## Token discovery
The token is the slug in the careers URL:
- `boards.greenhouse.io/{token}` → greenhouse token
- `jobs.lever.co/{token}` → lever token

Sources of tokens:
- HN "Who is hiring" comments (HTML-escaped; unescape before regex).
- YC detail page `props.jobsUrl` / job `applyUrl`.
- `site:` search is unreliable — prefer extracting from the comment/page.

## Pitfalls
- Slugs in HN comments are often STALE — the ATS API returns `Document not
  found` (Lever) or 404 (Greenhouse) when a company moved systems. Verify each
  token with a HEAD/JSON call before trusting it.
- Greenhouse `/departments` AND `/jobs` both 404 on a wrong token — the token
  itself is wrong, not the endpoint choice.
- Some sites block curl (careers.gitlab.com returns empty); static ones
  (skydio.com/careers) scrape fine. The API endpoints above don't have this
  problem — use them instead of scraping careers pages.

## Role classification (for ops-pain)
Categorize by dept/title keywords:
- OPS: support, customer success, operations, admin, accounting, accounts payable,
  data entry, clerk, finance, hr, people ops, legal, claims, billing, onboarding,
  bdr, sdr (outbound is automatable)
- ENG: engineering, engineer, developer, software, ai, machine learning, data
  (not "data entry"), product, design, research, platform, infrastructure, analyst,
  scientist, devops, sre
- GTM: sales, marketing, gtm, business development, growth, partnership,
  account executive, account manager, revenue

Check OPS before ENG before GTM (so "Data Entry" → OPS, not the "data"→ENG trap).
