---
name: ai-agency-company-discovery-pipeline
title: AI Agency Company Discovery & Enrichment Pipeline
description: Use when discovering AI-needy companies for outreach.
version: 1.0.0
author: Altair
license: MIT
tags:
  - prospecting
  - ai-services
  - company-discovery
  - enrichment
  - scoring
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# AI Agency Company Discovery & Enrichment Pipeline

A complete, automated pipeline for finding companies that need AI services, enriching them with firmographic data, scoring them against an ideal client profile, and generating daily ranked reports.

## Pipeline Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  Discovery      │────▶│  Enrichment      │────▶│  Scoring         │────▶│  Daily Report   │
│  (HN Algolia,   │     │  (employee,      │     │  (ai_need +      │     │  (Telegram/     │
│   job boards)   │     │   revenue,       │     │   target_fit +   │     │   console)      │
└─────────────────┘     │   funding, loc)  │     │   location_fit)  │     └─────────────────┘
                        └──────────────────┘     └──────────────────┘
```

## Database Schema (SQLite `~/.hermes/profiles/altair/ecosystem_central.db`, table `companies`)

| Column | Type | Purpose |
|--------|------|---------|
| `name`, `website`, `source_board` | TEXT | Company identity & provenance |
| `ai_need_score` | REAL (0-10) | How loudly they signal "we need AI" |
| `admin_job_ratio`, `ai_keyword_ratio` | REAL | Raw signals from job postings |
| `growth_flat_flag`, `recent_change_score`, `news_volume_uptick` | REAL/INT | Market signals |
| `tech_gap_flag`, `sentiment_pain_flag` | INT | Technical & sentiment signals |
| `employee_count_est`, `revenue_est_real`, `funding_stage` | INT/TEXT | Firmographics (enriched) |
| `city`, `state`, `country` | TEXT | Location |
| `location_fit_score` | REAL (0-1) | 1.0 exact metro, 0.5 state match, 0.0 elsewhere |
| `target_fit_score` | REAL (0-1) | Weighted: 0.4 employee + 0.3 revenue + 0.3 funding |
| `combined_score` | REAL (0-1) | 0.5×ai_need + 0.3×target_fit + 0.2×location_fit |
| `ideal_target_flag` | INT | 1 if within all preferred bands + location ≥ 0.5 |
| `signal_notes` | TEXT | Human-readable signal summary |

## Ideal Client Profile (Configurable)

| Dimension | Preferred Range | Scoring |
|-----------|----------------|---------|
| Employees | 50-200 | 1.0 in band; linear ramp 25→50; 0 <25 |
| Revenue (ARR) | $1M-$10M | 1.0 in band; linear falloff outside |
| Funding Stage | Seed, Series A | 1.0; Pre-Seed/Series B = 0.5 |
| Location | Twin Cities, Las Vegas, Orlando, Dallas, OKC | 1.0 exact metro; 0.5 state match |

## Scripts (in `scripts/`)

| Script | Schedule | Purpose |
|--------|----------|---------|
| `discover_companies.py` | Every 8h | Scrapes HN "Who is hiring" via Algolia API, extracts company names, computes AI-need signals |
| `enrich_company_target_fit.sh` | Every 8h (after discovery) | Estimates firmographics, computes all fit scores, updates DB |
| `daily_ai_agency_report.sh` | Daily 9am CDT | Generates ranked prospect report |

## Cron Jobs

| Job ID | Name | Schedule |
|--------|------|----------|
| `4e1fb30bb7ef` | Company Discovery + Target Fit Enrichment | Every 8h |
| `76977303e427` | Daily AI Agency Prospect Report | 0 9 * * * |

## Usage

```bash
# Run discovery manually
python3 /home/successbrian/.hermes/profiles/altair/scripts/discover_companies.py

# Run enrichment manually
bash /home/successbrian/.hermes/profiles/altair/scripts/enrich_company_target_fit.sh

# Generate report manually
bash /home/successbrian/.hermes/profiles/altair/scripts/daily_ai_agency_report.sh
```

## Key Implementation Details

### Discovery Script (`discover_companies.py`)
- Uses HN Algolia API (`https://hn.algolia.com/api/v1/search`) to fetch "Who is hiring" thread comments
- Parses company names from comment format: `"CompanyName | Details | City, State | TYPE"`
- Computes `admin_job_ratio` and `ai_keyword_ratio` from job description text
- `ai_need_score = min(10, admin_ratio×6 + ai_ratio×4)`
- Upserts into `companies` with `discovered_via='ai_agency'`

### Enrichment Script (`enrich_company_target_fit.sh`)
- Heuristics for missing data:
  - Employees: `job_count × 5` (capped 10-1000)
  - Revenue: `employees × $200k`
  - Funding: <50 emp → Seed, else Series A
- Location fit: exact metro match = 1.0; state match = 0.5
- Target fit: `0.4×emp_fit + 0.3×rev_fit + 0.3×funding_fit`
- Combined: `0.5×(ai_need/10) + 0.3×target_fit + 0.2×location_fit`
- Ideal target: all bands met + location ≥ 0.5

### Report Script (`daily_ai_agency_report.sh`)
- Queries top 10 by `combined_score`
- Shows: name, location, ai_need, employees, revenue, funding, all scores, signals
- Marks ⭐ for ideal targets

## Pitfalls & Fixes

1. **Variable collision in bash loop** - Used `state` as both loop variable and column value. Fixed by renaming loop variable to `pref_state`.
2. **HN Algolia API 502 errors** - Service occasionally unavailable; script handles gracefully with logging.
3. **Indeed/RemoteOK RSS feeds deprecated** - Switched to HN Algolia as primary source; needs backup sources.
4. **API key authentication** - HN Algolia uses same key as AnythingLLM; verify key works after service restarts.
5. **Test-data leaks into the live table** - verification runs insert placeholder rows with `source_board='test_data'` (e.g. "Acme Corp", "Beta LLC", "Gamma Inc") that are never cleaned up and float to the top of the scored list. Always check `source_board` before trusting results; delete `test_data` rows.
6. **Heuristic defaults masquerade as real enrichment** - `enrich_company_target_fit.sh` writes placeholder firmographics (50 employees / $10M revenue / "Series A" / "Unknown" city) when real data is missing. Because the re-enrichment WHERE clause keys on `... IS NULL`, those placeholders make rows look "already enriched" and they're never revisited. Leave fields NULL until real data exists — never fabricate defaults.
7. **The 24h `first_seen` window silently drops old rows** - `enrich_company_target_fit.sh` filters `AND first_seen >= datetime('now','-1 day')`, so any company not enriched within 24h of discovery is permanently skipped. Drop the filter, or key off `last_seen` instead.
8. **HN "Who is hiring" comments already contain the URL + headcount + roles** - the comment full text includes the jobs URL (Greenhouse `grnh.se/...` links, Lever, etc.), employee-count hints ("50 people"), and role descriptions. The discovery script kept only the bare name and discarded the rest, forcing a later web-search that is unreliable for ambiguous names. Re-scrape the full comment and parse name / URL / roles / headcount / location directly from it — no web-search needed to recover the URL.
9. **DB location is SQLite, not PostgreSQL** - the live `companies` table is in SQLite at `~/.hermes/profiles/altair/ecosystem_central.db`, NOT `ecosystem_central.companies` (PostgreSQL). Both `discover_companies*.py` and `enrich_company_target_fit.sh` hardcode `DB_PATH` to that SQLite file. Query SQLite, not Postgres.
10. **Pull the FULL dataset — don't pre-filter on assumptions the user never stated** - Brian explicitly corrected a US-only filter ("usa only is NOT a requirement") and asked for ALL 6,208 companies logged. When pulling a source, load everything and filter at query time; only apply a filter the user actually asked for.

## Extending the Pipeline

To add new data sources:
1. Add fetch function in `discover_companies.py`
2. Parse company names and job details
3. Call `upsert_company()` with computed signals
4. Test with `python3 discover_companies.py`

To adjust scoring weights:
- Edit `enrich_company_target_fit.sh` lines for `target_fit` and `combined_score` formulas
- Re-run enrichment on existing data

## Files in this Skill

- `scripts/discover_companies.py` — Discovery script
- `scripts/enrich_company_target_fit.sh` — Enrichment & scoring script
- `scripts/daily_ai_agency_report.sh` — Daily report generator
- `references/pipeline-verification.md` — Verification test results
- `references/ideal-client-profile.md` — Detailed profile configuration
- `references/free-ats-harvesting.md` — VERIFIED replacement: free Greenhouse/Lever JSON APIs + ops-pain scoring + free-only constraint. READ FIRST — the HN-header-scrape + heuristic-default path above is broken in practice.
- `references/yc-directory-algolia.md` — VERIFIED free YC Directory access: 6,208 companies, key capture + batch-bucketing pagination workaround, full field list. Preferred discovery source over HN for the 50–200 ICP.