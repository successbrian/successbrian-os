---
name: ai-services-prospecting-pipeline
title: AI Services Prospecting Pipeline
description: Discover AI-hiring companies, score ideal profile daily.
version: 1.0.0
author: Altair
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# AI Services Prospecting Pipeline

**Trigger**: When you need to build or maintain an automated pipeline that discovers companies signaling AI needs from job postings, enriches them with firmographic estimates, scores them against an ideal client profile, and produces daily ranked prospect reports.

**Scope**: Complete end-to-end system — discovery sources, enrichment heuristics, multi-dimensional scoring, automated reporting.

---

## Architecture Overview

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐     ┌──────────────────┐
│  Discovery      │────▶│  Enrichment      │────▶│  Scoring        │────▶│  Daily Report    │
│  (HN Algolia)   │     │  (emp/rev/fund/  │     │  (AI-need +     │     │  (Telegram/CLI)  │
│  "Who is hiring"│     │   location)      │     │   target-fit +  │     └──────────────────┘
└─────────────────┘     └──────────────────┘     │   location)     │
                                                   └─────────────────┘
```

**Database**: `ecosystem_central.db` → table `companies` (separate from MLM/health ecosystems)

---

## ⚠️ 2026 Update — supersedes the HN-only heuristic path below

The HN-comment → `job_count*5`/`emp*$200k` enrichment pipeline below is BROKEN in practice:
HN comments are free-form (no job text), the enrichment writes fake defaults that block re-runs,
and HN skews to companies far outside the 50–200 ICP. **Use these verified sources instead:**

- **YC Directory Algolia API** for the *who/where*: filter `team_size 50–200` + Active + Hiring + US → 161 ICP companies with website/headcount/location/industry, no search needed. → `references/yc-directory-algolia.md`
- **Free ATS harvesting (Greenhouse/Lever JSON)** for the AI-need signal (ops-pain = support/ops/clerical job ratio). → `references/ats-harvesting.md`

The sections below are retained as the historical pipeline spec; see "Known Pitfalls" #5–#8 for the corrections.

---

## Components

### 1. Discovery (`scripts/discover_companies_fixed.py`)
- **Source**: HN Algolia API `https://hn.algolia.com/api/v1/search` (no auth required)
- **Query**: Comments on the monthly "Ask HN: Who is hiring?" thread
- **Extraction**: Parses `CompanyName | Role | Location | TYPE` format from comment first lines
- **Filtering**: Rejects non-company text (sentences, job descriptions, conversational fragments)
- **Signals computed**: `admin_job_ratio`, `ai_keyword_ratio`, `ai_need_score` (0-10)
- **Output**: Upserts into `companies` with `discovered_via='ai_agency'`

### 2. Enrichment (`scripts/enrich_company_target_fit.sh`)
- **Employee estimate**: `job_count * 5` (capped 10-1000)
- **Revenue estimate**: `employees * $200k` (services industry heuristic)
- **Funding stage**: Seed (<50 emp), Series A (50+ emp)
- **Location**: Parsed from HN comment (city, state) or defaults to Unknown
- **Writes**: `employee_count_est`, `revenue_est_real`, `funding_stage`, `city`, `state`

### 3. Scoring (embedded in enrichment script)
| Dimension | Weight | Calculation |
|-----------|--------|-------------|
| **AI-need** | 0.5 | `(admin_ratio * 6) + (ai_ratio * 4)` normalized 0-1 |
| **Target-fit** | 0.3 | `0.4*emp_fit + 0.3*rev_fit + 0.3*funding_fit` |
| **Location-fit** | 0.2 | Exact metro=1.0, state match=0.5, else 0.0 |
| **Combined** | — | `0.5*ai_need + 0.3*target_fit + 0.2*location_fit` |

**Ideal target flag**: 1 if emp 50-200, rev $1M-$10M, funding Seed/Series A, location at least state match.

### 4. Daily Report (`scripts/daily_ai_agency_report.sh`)
- Queries top 10 by `combined_score`
- Outputs formatted prospect list with signals, location, fit scores
- Cron: daily 9:00 AM (`0 9 * * *`)

---

## Ideal Client Profile (Configurable)

| Dimension | Range | Falloff |
|-----------|-------|---------|
| Employees | 50-200 | Linear 0@25 → 1@50, 1@50-200, linear down to 0@500 |
| Revenue (ARR) | $1M-$10M | Linear below 1M, linear down to 0@30M |
| Funding | Seed, Series A | Pre-Seed/Series B = 0.5, else 0 |
| Location | Twin Cities, Las Vegas, Orlando, Dallas, OKC | Exact metro=1.0, state=0.5, else 0 |

---

## Automation

| Cron Job | Schedule | Purpose |
|----------|----------|---------|
| `Company Discovery + Target Fit Enrichment` | Every 8h | Pull HN comments → enrich → score |
| `Daily AI Agency Prospect Report` | Daily 9:00 AM | Generate ranked prospect report |

---

## Key Files (in `~/.hermes/profiles/altair/scripts/`)

| File | Purpose |
|------|---------|
| `discover_companies_fixed.py` | HN Algolia discovery with robust company extraction |
| `enrich_company_target_fit.sh` | Enrichment + multi-dimensional scoring |
| `daily_ai_agency_report.sh` | Formatted daily prospect report |

---

## Verification

Run the verification script (see `references/verification.md`) to confirm:
- All scripts executable
- Discovery finds live companies
- Enrichment populates all fields
- Scoring produces valid combined scores (0-1)
- Daily report generates correctly
- Test companies retain correct locations

---

## Known Pitfalls & Fixes

1. **HN Algolia auth failure** → Use public API `https://hn.algolia.com/api/v1/search` directly (no Bearer token needed). The AnythingLLM proxy at `localhost:3000` returns HTML, not JSON.

2. **Noisy company extraction** → HN comments contain sentences, not just company lines. Use strict validation:
   - Must match `CompanyName | ...` or `CompanyName - ...` format
   - 1-4 words, capitalized, no job-description keywords
   - Blacklist: "we are", "hiring", "senior", "engineer", "please", "contact", etc.

3. **Missing DB columns** → Schema evolved during build. Required columns:
   `ai_tech_stack_mentioned`, `ai_roles_detected`, `last_job_ad_scan`, `city`, `state`, `location_fit_score`, `target_fit_score`, `combined_score`, `ideal_target_flag`, `signal_notes`

4. **Enrichment defaults to Unknown** → Without website parsing or IP geolocation, city/state default to "Unknown". Location fit then scores 0.0. Fix: add website domain parsing or clearbit-like lookup.

5. **AI-need score = 0 for live companies** → Discovery computed `admin_ratio`/`ai_ratio` from the HN comment text, but HN "Who is hiring?" comments are free-form sentences ("Scribd (YC '06, ...) is hiring talented devs..."), NOT a `Name | Role | Location` pipe format — so there's no job text to score. **Fix (verified): harvest the ATS instead** — pull Greenhouse/Lever public JSON APIs for structured job titles + departments → ops-pain signal. See `references/ats-harvesting.md`.

6. **ATS URLs in HN comments are HTML-escaped** → They appear as `http:&#x2F;&#x2F;grnh.se&#x2F;gr84t3`. Must `html.unescape()` the comment text BEFORE regex-matching URLs, or every ATS link is missed. Also: many HN ATS links are STALE (~2 of 18 resolve) — treat them as hints, verify via the API, skip on 404.

7. **Fabricated enrichment defaults block re-enrichment** → `enrich_company_target_fit.sh` writes heuristic GUESSES (50 employees, $10M revenue, "Series A", "Unknown" city), not real data. Because the re-run filter is `WHERE <fields> IS NULL`, once it writes "Unknown"/50/$10M the fields are non-NULL and it never touches them again — permanently stuck with fake data. Also there's a `first_seen >= now - 1 day` window that skips anything older than 24h. Use a real firmographic source (see YC directory reference) or remove the fake-default writes.

8. **HN "Who is hiring?" skews too big** → Most commenters (neuralink, gitlab, instacart, atlassian, adyen, brex) are far outside the 50–200 ICP. Use the YC directory Algolia API instead — filter `team_size>=50 AND team_size<=200` → 616 companies (161 when Active+Hiring+US). See `references/yc-directory-algolia.md`.

---

## References

- `references/ats-harvesting.md` — Free Greenhouse/Lever JSON job harvesting + ops-pain categorization (the real AI-need signal)
- `references/yc-directory-algolia.md` — YC Directory Algolia API: key, field list, counts, team_size filter, "no founders" caveat
- `references/pipeline-audit-sep2026.md` — Session audit notes

---

## Support Files

- `scripts/discover_companies_fixed.py` — Discovery script
- `scripts/enrich_company_target_fit.sh` — Enrichment + scoring
- `scripts/daily_ai_agency_report.sh` — Daily report generator