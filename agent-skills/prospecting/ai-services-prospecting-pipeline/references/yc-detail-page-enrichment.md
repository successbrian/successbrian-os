# YC company detail-page enrichment (founders, social links, jobs, news)

**This supersedes the "no founders" caveat in `yc-directory-algolia.md`.** The Algolia
*index* has no people names, but each company's public detail page
(`ycombinator.com/companies/{slug}`) embeds a full JSON payload that DOES include founders
(plus LinkedIn/Crunchbase/GitHub, geo, and structured job postings). Scraping that page is
the free way to get decision-maker names + titles + LinkedIn for outreach.

## Method (no auth)

The detail page is a Vite/Inertia app that renders server-side and embeds its data in a
`data-page` attribute on the root element. Parse it:

```python
import re, html, json
raw = urllib.request.urlopen(f"https://www.ycombinator.com/companies/{slug}").read()
m = re.search(r'data-page="(.*?)"', raw.decode("utf-8", "ignore"), re.S)
d = json.loads(html.unescape(m.group(1)))
props = d["props"]           # keys: company, jobPostings, jobsUrl, newsItems, launches, ...
c = props["company"]
```

## What's inside `props.company` (beyond the Algolia index)

- `founders`: list of `{user_id, is_active, founder_bio, full_name, title, avatar_thumb_url,
  twitter_url, linkedin_url, has_email}` — the PEOPLE (decision-makers). title is e.g.
  "Founder/CEO", "Founder/CTO".
- `linkedin_url` (company LinkedIn), `twitter_url`, `fb_url`, `cb_url` (Crunchbase org URL),
  `github_url`
- `year_founded`, `city`, `country`, `location`
- `primary_group_partner` (YC partner who led the deal)
- `ycdc_status`

`props.jobPostings`: list of `{id, title, url, applyUrl, location, type, role, prettyRole,
roleSpecificType, salaryRange, equityRange, minExperience}` — structured jobs (note: applyUrl
routes through YC's `workatastartup.com`, NOT the company's real ATS).

`props.newsItems`: `{title, url, date, source}` — where they've been written about.

## `has_email` nuance (important for outreach)

Every founder carries `has_email: true`, which means **YC has their email on file** — it does
NOT expose the actual address. We get `full_name` + `title` + `linkedin_url`, not raw emails.
To get actual emails you'd go through YC's Work-at-a-Startup platform or enrich LinkedIn
separately. Don't over-promise "emails" — it's names + titles + LinkedIn.

## Verified results (all 6,208 companies, Sep 2026)

- 6,208 detail records
- **11,727 founders** (names + titles + LinkedIn)
- 5,754 job postings
- 4,557 news items
- 5,754 companies with a LinkedIn URL

## Script + schema

- `~/.hermes/profiles/altair/scripts/yc_detail_enrich.py` — concurrent (ThreadPoolExecutor,
  5 workers), ~13 req/sec, 0 errors across all 6,208. Resumable (skips rows where
  `details_fetched_at` is already set). Polite retry/backoff on 429/5xx.
- Tables (SQLite, `ecosystem_central.db`): `yc_company_details` (linkedin/twitter/cb/github,
  year_founded, city, country, group_partner, status), `yc_founders` (company_yc_id + user_id
  PK, full_name, title, bio, linkedin, twitter, has_email, is_active), `yc_job_postings`,
  `yc_news`.

## Pitfalls

- The `data-page` value is HTML-escaped (`&quot;` etc.) — `html.unescape()` BEFORE `json.loads`
  or you get a parse error.
- `avatar_thumb_url` is a signed S3 URL with `X-Amz-Expires=3600` — it expires in an hour;
  treat as cosmetic, don't rely on it downstream.
- Some companies legitimately have no website (PNOĒ) — don't assume `website` is always present.
- `batch` here is the short form (`"S13"`), unlike the Algolia index's long form (`"Summer 2013"`).
