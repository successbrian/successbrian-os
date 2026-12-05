---
name: free-company-data-sources
description: "Use when enriching companies from free data sources."
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Free Company Data Sources

Use when building a prospect/company dataset or enriching companies from FREE public
sources — company records, founders, job postings, recruiting source, funding/geo
signals. No paid APIs (Clearbit / Crunchbase / Serper). This user ALWAYS wants free
angles first; only reach for paid sources if he explicitly opens that door.

## Sources (all free, no auth)
1. **YC Startup Directory** — Algolia API. ~6,200 companies with name, website, team_size,
   batch, status, industry, location, hiring flag. Detail pages add founders (names +
   titles + LinkedIn + has_email), job postings, news, LinkedIn/Crunchbase/GitHub URLs,
   year_founded/city/country. → `references/yc-directory-algolia.md`
2. **ATS job boards** — Greenhouse / Lever / Ashby public JSON APIs return open jobs +
   departments + locations. This is the ops-pain / "who's hiring for what" signal. → `references/ats-job-apis.md`
3. **HN "Who is hiring"** — Algolia API. Each monthly thread's comments carry company
   name + ATS URL; scrape the full archive to build a cross-company recruiting-source
   index. → `references/hn-who-is-hiring.md`

## Core patterns
- **Algolia search caps pagination at 1000 hits.** To enumerate a full index, bucket over
  a facet (e.g. YC `batch`, ~50 values of <400 each) and fetch each bucket.
- **Prefer JSON API endpoints for detection.** HTML/SPA job boards (ashby, workable,
  recruitee, breezy) return HTTP 200 for NONEXISTENT slugs (the SPA shell renders "not
  found" client-side). Detecting "200 + keyword in body" gives false positives. The JSON
  APIs (greenhouse/lever/ashby) return a clean 404 or `{"ok":false}` — use those.
- **HTML-unescape before extracting URLs.** HN Algolia returns `comment_text` with URLs
  like `http:&#x2F;&#x2F;grnh.se&#x2F;abc`; `html.unescape` + strip tags first, or your URL
  regex finds nothing.
- **Store a `raw` JSON column** alongside parsed columns so no source field is ever lost.

## Pitfalls
- Slug-based ATS detection is low-coverage (~12%): a company's YC slug usually ≠ its ATS
  token. Domain-base + variant probing (`inc`/`com`/`app`/`get`/`hq`) is slow AND low-yield
  (~4%) — not worth it. The website→careers-page follow is the real fallback.
- YC's Algolia key is a *secured* key that is URL-encoded Base64; pass the **Base64 form**
  (after `urllib.parse.unquote`) as the key — decoding it further to a string returns 400.
- Job "apply" URLs on the YC directory route through `workatastartup.com`, NOT the
  company's own ATS — so you can't infer ATS from YC job links; probe the ATS directly.
- SQLite: when a background enrichment crawler writes the same DB, don't run a second
  writer concurrently (lock contention). Sequence the crawls.
