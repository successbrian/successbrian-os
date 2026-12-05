# AI Agency Scout Reference

## Context
Brian's AI services agency: find companies that need AI help, enrich them, pitch custom AI services.
Separate from MLM skins/companies. Income stream label: `ai-services`.

## AnythingLLM Workspaces
- `ai-agency` — company intel, competition research, outreach
- `ai-appliances-coaching` — Brian's appliances/coaching program

## Target Profile
- Employees: 50-200 (linear ramp 0 at 25 to 1.0 at 50; 0 below 25)
- Revenue: $1M-$10M ARR
- Funding: Seed/Series A preferred
- Locations: Twin Cities, Las Vegas, Orlando, Dallas, OKC preferred; open nationwide

## Scoring Weights
- AI-need score: 0.5 (0-10 normalized to 0-1)
- Target-fit score: 0.3 (employee/revenue/funding)
- Location fit: 0.2 (exact metro=1.0, state match=0.5, else=0.0)
- Combined score: weighted sum above

## AI-Need Signals
- Admin/sales job ratio in postings
- Growth stagnation (flat hiring/traffic)
- Recent changes (layoffs, leadership, M&A)
- News volume uptick
- Tech-gap flag (no AI tools mentioned)
- Hiring urgency flag
- Sentiment pain ("manual", "slow", "error")

## DB Schema
`ecosystem_central.companies` + `ecosystem_central.people`
Columns: discovered_via, ai_need_score, target_fit_score, combined_score, ideal_target_flag, location_fit_score, employee_count_est, revenue_est_real, funding_stage, city, state, country

## Cron
- Discovery: every 4h via job-board scraper
- Enrichment: every 4h via enrich_company_target_fit.sh
- Output: Telegram digest of top combined-score prospects

## Key Insight
Keep ALL companies discovered. Deep-enrich only high combined-score prospects. Signal-first, not just keyword matching.
