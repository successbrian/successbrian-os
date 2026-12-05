# Free ATS Job Harvesting (Greenhouse / Lever)

The definitive, free, no-auth way to get *what positions a company is hiring for* —
which is the core AI-need signal (ops-pain = manual/automatable work ratio).

## Why this replaces the HN-only approach

HN "Who is hiring?" comments are free-form sentences ("Scribd (YC '06, ...) is hiring
talented devs..."), NOT the assumed `Name | Role | Location` pipe format. They contain
the ATS URL but HTML-escaped. Trying to compute ai_need_score from the comment text alone
yields 0 for almost every company. Pull the ATS API instead — it gives structured job
titles + departments + locations directly.

## Endpoints (no auth, no keys)

Greenhouse:
- `https://boards-api.greenhouse.io/v1/boards/{token}/jobs`          → list of jobs (title, location.name, updated_at)
- `https://boards-api.greenhouse.io/v1/boards/{token}/departments`   → department breakdown with nested jobs (BEST for ops-pain)

Lever:
- `https://api.lever.co/v0/postings/{token}?mode=json`               → list; each posting has `text` (title) + `categories.department/team/location`

`{token}` is the slug in the careers URL: `boards.greenhouse.io/{token}` or `jobs.lever.co/{token}`.

Verified live: greenhouse `intercom` → 119 jobs across 25 departments; lever `wealthfront` → 24 postings with departments.

## Token discovery

1. From the HN comment — ATS URLs are embedded but HTML-escaped. MUST `html.unescape()` the
   comment text BEFORE regex-matching URLs. Encoded form looks like
   `http:&#x2F;&#x2F;grnh.se&#x2F;gr84t3`; after unescape it's `http://grnh.se/gr84t3`.
2. Regex: `boards\.greenhouse\.io/([a-z0-9_-]+)` and `jobs\.lever\.co/([a-z0-9_-]+)` → capture group(1) = token.
3. Many HN ATS links are STALE (lever returns `{"ok":false,"error":"Document not found"}`, greenhouse 404).
   ~2 of 18 resolve cleanly. Treat ATS URL from a comment as a *hint*, verify with the API, skip on 404.

## ops-pain categorization (the signal)

Classify each job by department + title keyword into OPS / ENG / GTM / OTHER:

- OPS (automatable manual work = the buy-AI signal): support, customer success, operations,
  admin, accounting, accounts payable, data entry, clerk, g&a, finance, hr, people ops,
  facilities, legal, claims, billing, onboarding, bdr, sdr
- ENG (they build their own tech): engineering, engineer, developer, software, ai, machine
  learning, data (but NOT "data entry"), product, design, research, platform, infrastructure,
  analyst, scientist, devops, sre
- GTM (closing, not automatable the same way): sales, marketing, gtm, business development,
  growth, partnership, account executive, account manager, revenue

`ops_pain = (OPS + OTHER) / total`. High ops_pain → strong AI-services prospect (Gemini's
top predictive signal, weight 0.45 in its model).

## Pitfalls

- **"Account Executive" falls through to OTHER** if GTM keywords don't include it — it must
  map to GTM. Verified bug; fixed by adding `account executive`, `account manager`, `revenue`.
- `bdr`/`sdr` are outbound (automatable) → keep them in OPS, NOT GTM.
- `data entry` must match OPS *before* the generic `data` keyword in ENG (check OPS first).
- Fetch with a real User-Agent header; both APIs are public but some boards 404 (stale/renamed token).

## Verified scripts

- `~/.hermes/profiles/altair/scripts/hn_ats_extractor.py` — re-scrapes HN comments, extracts ATS URLs (with the unescape fix)
- `~/.hermes/profiles/altair/scripts/ats_job_harvester.py` — fetches Greenhouse/Lever jobs, categorizes, computes ops-pain
