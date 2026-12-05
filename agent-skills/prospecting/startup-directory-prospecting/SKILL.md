---
name: startup-directory-prospecting
description: Use when pulling YC/startup-directory data for lead gen.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Startup Directory Prospecting

Free, key-free extraction of company, founder, and job data from startup
directories (Y Combinator) and ATS boards (Greenhouse / Lever), for
prospecting and lead enrichment.

## When to use
- Enriching a company list with founders (decision-makers), open jobs
  (the "ops-pain" AI-need signal), social links, and firmographics.
- Replacing flaky web-search URL discovery with deterministic API pulls.
- Sourcing companies in a specific size band (e.g. 50–200 employees) —
  HN "Who is hiring?" skews too-big; the YC directory filters on team_size.

## The two-part source stack
1. **YC directory Algolia API** → company records (name, website, team_size,
   batch, status, industry, location, isHiring). NO founders. ~6,208 rows.
2. **YC detail pages** (one per company) → founders (names + titles + LinkedIn
   + `has_email`), social links (LinkedIn/Twitter/Crunchbase/GitHub),
   year_founded/city/country, and structured job postings.
3. **ATS APIs** (Greenhouse/Lever) → the open-positions department breakdown,
   which is the ops-pain signal (support/ops/clerical ratio).

Full endpoints, key handling, and field structures live in:
- `references/yc-directory-api.md`
- `references/ats-job-apis.md`

## Pitfalls (learned the hard way)
- **Algolia "secured API key"**: pass the Base64 form, NOT the decoded string.
  Decoding the Base64 yields `hex + queryParams`; using that decoded value as
  the `X-Algolia-API-Key` returns HTTP 400. Use the raw Base64 blob.
- **Pagination cap**: Algolia search caps pagination at 1,000 hits. To enumerate
  the full directory, bucket by a low-cardinality facet (`batch` — 50 values,
  each <400 companies) and filter `batch:"<name>"`. The `/browse` endpoint needs
  a key with browse permission (403 for the public search key).
- **HN "Who is hiring" `comment_text` is HTML-escaped**: URLs appear as
  `http:&#x2F;&#x2F;grnh.se&#x2F;gr84t3`. `html.unescape` + strip tags before
  extracting URLs, or you'll get zero ATS links.
- **Firmographic heuristics are unreliable**: `job_count × 5 = employees` and
  `employees × $200k = revenue` produce garbage for the 50–200 band. Prefer the
  YC `team_size` field (self-reported, but far better than guesses).
- **The YC index has NO founders** — founders only exist on the detail page.
  Don't waste queries probing the index for a `founders` field.

## Scoring (ops-pain → who buys AI automation)
Ops_Pain = (support + ops + clerical + data-entry openings) / total openings.
A high ratio = drowning in manual work = the prospect. Dept source: Greenhouse
`/departments` endpoint or Lever `categories.department`.

## Scripts (already built, re-runnable)
- `scripts/yc_directory_pull.py` — pulls all YC companies into `yc_companies`
  (buckets by batch; upserts; tracks `first_seen`/`fetched_at`).
- `scripts/yc_detail_enrich.py` — fetches each detail page → `yc_founders`,
  `yc_job_postings`, `yc_news`, `yc_company_details`. Resumable, polite (5 workers).
- `scripts/ats_job_harvester.py` — Greenhouse/Lever → `job_positions` + ops-pain.
- `scripts/yc_monthly_refresh.py` — monthly cron entrypoint (silent unless new).

## DB (SQLite)
`/home/successbrian/.hermes/profiles/altair/ecosystem_central.db` — tables:
`yc_companies`, `yc_company_details`, `yc_founders`, `yc_job_postings`, `yc_news`.
