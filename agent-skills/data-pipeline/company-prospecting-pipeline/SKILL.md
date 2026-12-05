---
name: company-prospecting-pipeline
category: data-pipeline
description: Company prospecting pipeline framework
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.

## When to Use
- Building a pipeline to discover companies that signal a need for AI services
- Creating a system to enrich company data with employee count, revenue, funding, and location estimates
- Scoring companies based on AI-need signals and ideal client profile fit
- Generating prioritized prospect lists for outreach and engagement
- Setting up automated discovery, enrichment, and reporting workflows
- Separating prospecting pipelines from other domains (MLM, health, etc.)

## Steps

### 1. Discovery Phase
Pull companies from public sources (job boards, news, social media, etc.) and extract raw signals:
- Use RSS feeds, APIs, or web scraping to find companies posting jobs or mentioning hiring
- Extract company name, website, and source board for each job posting
- Deduplicate companies by name and website
- Calculate initial AI-need signals from job posting data:
  - Admin/sales job ratio (proportion of non-technical roles that could be automated)
  - AI keyword mentions in job descriptions (indicating investment in AI)
  - Growth stagnation signals (declining job posts, flat hiring)
  - Recent change signals (layoffs, leadership changes, product pivots)
  - News volume uptick (increasing media attention)
  - Tech gap flag (lack of AI-related roles despite hiring)
  - Sentiment pain (mentions of "manual", "slow", "error", "wait time" in discussions)
- Store raw discoveries in a companies table with discovered_via='ai_agency'

### 2. Enrichment Phase
Enrich discovered companies with target-fit data:
- Estimate employee count (LinkedIn scraping, job_count × 5 heuristic, or public data)
- Estimate revenue (public Crunchbase/news or industry-average × employees)
- Determine funding stage (Crunchbase news, hiring/layoff signals, or heuristics)
- Parse location (website/contact data or IP geolocation fallback)
- Calculate target-fit score based on ideal client profile:
  - Employee count fit: 1.0 for 50-200 employees; linear ramp from 0 at 25 to 1.0 at 50; 0.0 for <25
  - Revenue fit: 1.0 for $1M-$10M ARR; linear falloff outside range
  - Funding fit: Seed/Series A = 1.0; Pre-Seed/Series B = 0.5; else 0.0
- Calculate location-fit score based on preferred geographies:
  - Exact metro match (Twin Cities, Las Vegas, Orlando, Dallas, OKC) = 1.0
  - State match only = 0.5
  - Else = 0.0
- Calculate combined score: 0.5×(AI-need/10) + 0.3×target-fit + 0.2×location-fit
- Flag ideal targets (ideal_target_flag=1) when all target-fit dimensions are within preferred ranges

### 3. Scoring & Prioritization
Score and prioritize companies for outreach:
- AI-need score (0-10): Weighted combination of raw signals from discovery
- Target-fit score (0-10): Weighted combination of employee, revenue, and funding fit
- Location-fit score (0-10): Based on geography match to preferred areas
- Combined score (0-1): 0.5×(AI-need/10) + 0.3×target-fit + 0.2×location-fit
- Sort prospects by combined score descending for outreach prioritization
- Include signal explanations in reports (why each company scored high)

### 4. Reporting & Outreach
Generate actionable reports and enable outreach:
- Daily/weekly reports showing top prospects by combined score
- Include: name, website, location, AI-need score, target-fit components, location fit, combined score
- Show top 2-3 signals that contributed to high AI-need score
- Link to enrichment data for contacts (when available via holehe/maigret)
- Track outreach attempts in a separate table (outreach_log)
- Measure response rates by signal type and refine scoring over time

## User Preference (Important)
- **Plain language over code**: When describing steps or reporting results, use plain sentences and avoid code blocks unless the user explicitly requests them. The user has indicated frustration with verbose code dumps and prefers simple, direct language.
- **Database‑first approach**: Prefer SQL‑based cleanup and verification over script‑only approaches, since the PostgreSQL server is the authoritative source for company data.
- **Session learnings belong in skills**: When a session produces useful patterns, fixes, or workflows, update the relevant skill with those learnings rather than creating one‑off memories. This keeps the skill library current and prevents repeating the same work.
- **Autonomous action over permission-seeking**: The user prefers proactive fixes. When you identify a clear problem (e.g., slow query, missing index, stalled workers), fix it first and report the result. Don't ask "should I?" for obvious improvements.
- **Pipeline thinking applies across domains**: The same patterns of discovery → enrichment → scoring → reporting used for people enrichment (MSV, Vera, Holehe, etc.) can be applied to company prospecting. Key adaptations include:
    * Discovery: Use public sources (job boards, news, social media) instead of existing person records
    * Enrichment: Estimate structured data (employee count, revenue, funding) using heuristics or light scraping
    * Scoring: Combine domain-specific signals (AI-need, growth signals) with target-fit criteria (size, revenue, location)
    * Reporting: Generate prioritized lists with signal explanations for actionable outreach

## Specific Implementation Notes (from 2026-09-11 Session)
- This session validated HN Show HN + GitHub commit extraction as a viable business credit prospecting method
- GitHub search/commits API returns HTTP 422 for some usernames - treat as no result, continue
- Duplicate check SQL must qualify column names (p.id) to avoid AmbiguousColumn errors
- Handle-only git names (e.g., "Ted") need name derivation from email local part: "tedpower@gmail.com" → "Ted Power"
- .edu email domains should be rejected for business credit prospects (student filter)
- **Session reference file**: See `references/session-2026-09-11-bc-scout.md` for the full working pipeline, prospect list, SQL patterns, and verified results from this run.

## Specific Implementation Notes (from 2026-09-08 Session)
  - Raw AI-need signals: ai_need_score, admin_job_ratio, growth_flat_flag, recent_change_score, news_volume_uptick, tech_gap_flag, hiring_urgency_flag, sentiment_pain_flag, signals_updated_at, discovered_via, signal_notes
  - Target-fit dimensions: employee_count_est, revenue_est_real, funding_stage, city, state, country
  - Scoring outputs: location_fit_score, target_fit_score, combined_score, ideal_target_flag
- Discovery script sources: HN Algolia API for "Who is hiring" comments (when functional)
  - Handles invalid JSON responses gracefully (checks for empty/data-less responses)
  - Extracts company names from HN comments using pattern matching (first segment before '|')
  - Filters out non-company terms and very short names
  - Aggregates signals across multiple comments for same company
- Enrichment heuristics (from enrich_company_target_fit.sh):
  - Employee count: job_count × 5 heuristic (capped at 10-1000 employees)
  - Revenue: employee_count × $200,000 (services industry heuristic)
  - Funding stage: Seed for <50 employees, Series A for ≥50 employees (hiring-based heuristic)
  - Location: defaults to "Unknown" when missing from source data
- Scoring calculations (from enrich_company_target_fit.sh):
  - Employee fit: 1.0 for 50-200 employees; linear ramp from 0 at 25 to 1.0 at 50; 0.0 for <25 employees
  - Revenue fit: 1.0 for $1M-$10M ARR; linear falloff below 1M (revenue/1M) and above 10M (1 - ((revenue/1M - 10)/20))
  - Funding fit: Seed/Series A = 1.0; Pre-Seed/Series B = 0.5; else 0.0
  - Location fit: 1.0 for exact metro match (Twin Cities, Las Vegas, Orlando, Dallas, OKC); 0.5 for state match only; 0.0 otherwise
  - Target fit score: 0.4×employee_fit + 0.3×revenue_fit + 0.3×funding_fit
  - Combined score: 0.5×(AI-need/10) + 0.3×target-fit + 0.2×location-fit
  - Ideal target flag: 1 when employee count 50-200, revenue $1M-$10M, funding Seed/Series A, and location match (metro or state)
- Location scoring references: preferred metros = "Twin Cities Las Vegas Orlando Dallas OKC"; preferred states = "MN WI NV FL TX OK"
- Cron jobs: Discovery runs every 8 hours; enrichment runs on companies discovered in last 24h that need enrichment
- Separation: This pipeline uses ecosystem_central.db and is separate from MLM/health ecosystems (people_unified.db, oliabo_leads, etc.)
- Error handling: Discovery script validates JSON response before processing; enrichment script handles NULL/default values gracefully