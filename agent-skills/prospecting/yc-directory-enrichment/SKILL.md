---
name: yc-directory-enrichment
description: Use to build a YC + HN company prospecting database.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# YC Directory Enrichment Pipeline

Build a rich company prospecting database from Y Combinator's public directory + HN "Who is hiring", entirely free (no paid APIs).

## The free sources (all verified working)
- **YC company list** — Algolia index `YCCompany_production`, app id `45BWZJ1SGC`. Public search-only key is Base64-embedded in YC's frontend JS. See `scripts/yc_directory_pull.py` for the key + query logic.
- **YC company detail pages** — `ycombinator.com/companies/{slug}` embeds a full JSON blob in the `data-page` HTML attribute (Inertia.js). It has founders (name/title/bio/linkedin/twitter/has_email), linkedin/twitter/crunchbase/github URLs, year_founded, city, country, job postings (role/department/location/salary), and news.
- **HN Algolia** — `hn.algolia.com/api/v1` (free, unauthenticated). For "Who is hiring" history and per-company mention counts.
- **ATS JSON APIs** — reliable 200/404 detection:
  - Greenhouse: `boards-api.greenhouse.io/v1/boards/{token}/jobs` (200 + `"jobs"` = exists, 404 = not)
  - Lever: `api.lever.co/v0/postings/{token}?mode=json` (200 array = exists, `{"ok":false}` = not)
  - Ashby: `api.ashbyhq.com/posting-api/job-board/{token}` (200 + `"jobs"` = exists, 404 = not)

## Key pitfalls (learned the hard way)
1. **Algolia pagination caps at 1000.** You CANNOT page past ~1000 results via search. To enumerate all 6,208, bucket by `batch` facet (each YC cohort is <400 companies), fetch each cohort separately. The browse endpoint is 403 for the public key.
2. **The YC key is double-encoded.** In the frontend URL it's URL-encoded Base64. Use it as the Base64 form directly (unquote the URL param ONCE, do NOT base64-decode it before passing as `X-Algolia-API-Key`).
3. **HTML ATS detection = false positives.** `jobs.ashbyhq.com/{slug}` (and workable/recruitee/breezy HTML) returns HTTP 200 for nonexistent companies (SPA shell renders "not found" client-side). Use ONLY the JSON APIs above. DoorDash was wrongly flagged as Ashby via HTML.
4. **YC job `applyUrl` all route through `workatastartup.com`** (YC's own board) — they do NOT reveal the company's real ATS. Detect ATS directly via the JSON APIs.
5. **HN comment URLs are HTML-escaped** (`http:&#x2F;&#x2F;grnh.se&#x2F;...`). `html.unescape()` + strip `<...>` tags before regex-extracting ATS URLs.
6. **grnh.se = Greenhouse shortlinks.** Count `greenhouse_short` as `greenhouse` in the reverse index.
7. **`founders` has a `has_email` flag (all true) but NOT the actual email** — it signals YC has the email, not that we do. We get name/title/linkedin only.

## Scripts (all in scripts/)
- `yc_directory_pull.py` — pull all companies (batch-bucketed), upsert into `yc_companies` with `first_seen`/`fetched_at` (first_seen preserved across re-pulls via `COALESCE`).
- `yc_detail_enrich.py` — scrape detail pages → `yc_company_details`, `yc_founders`, `yc_job_postings`, `yc_news`. Resumable (skips `details_fetched_at` set).
- `yc_ats_detect.py` — slug-based ATS detection (reliable JSON APIs) → `yc_recruiting`.
- `yc_hn_mentions.py` — per-company HN mention count → `yc_hackernews_mentions`.
- `hn_hiring_history.py` — all "Who is hiring" threads → `hn_hiring` (name, ats_kind, ats_value, month).
- `yc_monthly_refresh.py` — cron entrypoint: pull + enrich, report new companies (silent if none).

## Resulting tables/views
- `yc_companies` (6,208), `yc_company_details`, `yc_founders` (~11.7k people), `yc_job_postings`, `yc_news`
- `yc_recruiting` (ATS per YC company), `hn_hiring` (ATS per HN company)
- `yc_hackernews_mentions`
- Views: `yc_peers` (similar companies by subindustry), `ats_index` (ATS → distinct companies, ~4.9k)

## Founder migration & scoring (added Sep 2026)
- `yc_migrate_founders.py` — migrate founders SQLite → `people_unified.people` (source='yc_founder'), company → `people.business_affiliations`. Dedup by normalized LinkedIn URL (only ~8k existing people have one). Name split = last-space heuristic.
- `yc_backfill_state.py` — parse `all_locations` ("San Francisco, CA, USA" → city+state) and backfill `people.people.state` (US 2-letter only; non-US stays NULL). ~72% of founders end up with a state.
- `yc_email_candidates.py` — generate first.last@domain guesses + validate domain MX (DNS) → `people.emails` (source='yc_founder_guess', validation_status='unverified'). No SMTP RCPT (port 25 blocked).
- `yc_rank_prospects.py` — ops-pain score: 0.40 ops-hiring ratio + 0.25 team-size sweet-spot (51-200) + 0.20 hiring velocity + 0.15 industry ops-intensity. Stores `yc_prospect_scores`, prints ranked list.

## Infrastructure limits (verified)
- Outbound port 25 (SMTP) is blocked → cannot RCPT-verify emails.
- Bing/DDG/Qwant/Mojeek all serve JS-rendered pages or bot-block plain curl from this host. Local SearXNG (docker `searxng-alpha`, port 8891, config at `/opt/searxng-config/settings.yml`) returns empty results even with bing/qwant enabled. Only working scriptable search = the Hermes `web_search` tool, degraded for person-name queries. Do NOT re-diagnose this — it's a known host limitation.

## Monthly refresh
Cron job (no_agent) runs `yc_monthly_refresh.py` on `0 9 1 * *`. It re-pulls (catches new companies via first_seen), enriches new ones, and delivers a report only when something new appears.
