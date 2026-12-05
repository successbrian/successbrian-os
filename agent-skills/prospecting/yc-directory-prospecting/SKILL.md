---
name: yc-directory-prospecting
description: Use when pulling/enriching Y Combinator's company directory.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# YC Directory Prospecting

Y Combinator's public directory (ycombinator.com/companies) is a free, rich lead
source: ~6,200 companies with team size, batch, website, industry, location,
hiring flag — plus founders (names + LinkedIn), job postings, news, and their
recruiting ATS. No auth needed; everything is public JSON. This is the fix for
"all the leads are too big" — you can filter to any team-size / status / hiring
slice at query time.

## Scripts (in ~/.hermes/profiles/altair/scripts/)
- `yc_directory_pull.py` — pull all companies into `yc_companies` (batch bucketing + first_seen tracking)
- `yc_detail_enrich.py` — enrich founders/jobs/news/social into `yc_founders`, `yc_job_postings`, `yc_news`, `yc_company_details`
- `yc_ats_detect.py` + `yc_ats_detect_pass2.py` — detect recruiting ATS (slug → domain+variants)
- `yc_hn_mentions.py` — HN mention counts per company
- `yc_monthly_refresh.py` — monthly cron wrapper (pull + enrich + report new; silent when none)

## Core access techniques
### 1. Algolia API (base company list)
- App ID `45BWZJ1SGC`, index `YCCompany_production`.
- The public search-only key is a Base64-encoded "secured key" embedded in YC's own
  frontend JS — capture it from network traffic on ycombinator.com/companies (it's the
  `x-algolia-api-key` URL param). Pass the **Base64 form AS-IS (do NOT decode)** as
  `X-Algolia-API-Key`. It rotates; if you get 403, re-capture.

### 2. Pagination (get past the 1,000-hit cap)
- Algolia search pagination caps at 1,000; the `/browse` endpoint is 403 on the
  search-only key. Enumerate the `batch` facet (~50 cohorts, each <400) and fetch each
  with `filters: batch:"..."` to pull all 6,208.

### 3. Detail page (founders / jobs / social — NOT in the index)
- `ycombinator.com/companies/{slug}` embeds HTML-escaped JSON in `data-page="..."`.
  `html.unescape()` it, then `props.company` has `founders` (full_name, title,
  linkedin_url, has_email), linkedin/twitter/crunchbase/github URLs, year_founded, city,
  country. `props.jobPostings` = structured jobs (role, prettyRole, location, salary).
- The Algolia index does NOT carry founders — only detail pages do.

### 4. ATS detection — use JSON APIs only
- Greenhouse: `boards-api.greenhouse.io/v1/boards/{token}/jobs` → 200 + `"jobs"` = exists
- Lever: `api.lever.co/v0/postings/{token}?mode=json` → 200 JSON array = exists
- Ashby: `api.ashbyhq.com/posting-api/job-board/{token}` → 200 + `"jobs"` = exists
- **PITFALL:** HTML ATS pages (`jobs.ashbyhq.com/{token}`, `{token}.workable.com`) return
  HTTP 200 for nonexistent companies (SPA shells) → false positives. JSON APIs only.
- Slug-only matching is ~12% coverage; add domain + variant probing (`base`,
  `base+inc/com/app`, `get+base`) to lift it.

### 5. HN mentions
- `hn.algolia.com/api/v1/search?query={name}` → `nbHits` + top hits (title, url, points).

## Pitfalls
- The datastore is **SQLite** (`ecosystem_central.db`), NOT PostgreSQL — verified earlier
  and wasted several queries on the wrong assumption.
- The local `:8888` "SearXNG" returns a `"OK"` stub, not real search. The web_search
  backend is degraded (returns garbage for entity disambiguation). Don't rely on web
  search to find company URLs — pull them from structured sources (YC, ATS APIs) instead.
- Running two enrichment crawls concurrently → SQLite "database is locked". Run
  sequentially, or enable WAL mode.
- YC jobPosting `applyUrl`s all route through `workatastartup.com` (YC's board), so they
  don't reveal the company's real ATS — detect ATS separately.

Full endpoint/schema/field reference: `references/yc-data-access.md`.
