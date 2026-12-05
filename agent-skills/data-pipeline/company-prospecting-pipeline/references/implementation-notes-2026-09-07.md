# Company Prospecting Pipeline Implementation Notes (2026-09-07)

## Database Schema
The `ecosystem_central.companies` table was designed with these columns:

### Raw AI-Need Signals (0-10 scale where applicable)
- `ai_need_score`: Combined AI-need score (0-10)
- `admin_job_ratio`: Ratio of admin/sales jobs to total jobs (0-1)
- `growth_flat_flag`: 1 if growth stagnation detected
- `recent_change_score`: Count of recent changes (layoffs, leadership changes)
- `news_volume_uptick`: Week-over-week news volume change
- `tech_gap_flag`: 1 if AI-related roles missing despite hiring
- `hiring_urgency_flag`: 1 if urgent hiring signals detected
- `sentiment_pain_flag`: 1 if pain points mentioned in discussions
- `signals_updated_at`: Timestamp of last signal update
- `discovered_via`: Source of discovery (defaults to 'ai_agency')
- `signal_notes`: Human-readable explanation of signals

### Target-Fit Dimensions
- `employee_count_est`: Estimated employee count
- `revenue_est_real`: Estimated annual revenue (USD)
- `funding_stage`: Funding stage (Pre-Seed, Seed, Series A, Series B, etc.)
- `city`, `state`, `country`: Location information

### Scoring Outputs
- `location_fit_score`: 0.0-1.0 (1.0 = exact metro match, 0.5 = state match)
- `target_fit_score`: 0.0-1.0 (weighted combination of employee, revenue, funding fit)
- `combined_score`: 0.0-1.0 (0.5×AI-need/10 + 0.3×target-fit + 0.2×location-fit)
- `ideal_target_flag`: 1 if within all preferred bands

## Heuristics Used in Enrichment Script
1. **Employee Count**: `job_count × 5` (rough estimate, capped 10-1000)
2. **Revenue**: `employee_count × $200,000` (services industry heuristic)
3. **Funding Stage**: 
   - <50 employees → "Seed"
   - ≥50 employees → "Series A"
4. **Location Scoring**:
   - Exact metro match (Twin Cities, Las Vegas, Orlando, Dallas, OKC) = 1.0
   - State match only = 0.5
   - Else = 0.0

## Scoring Weights
- AI-need component: 50% of combined score
- Target-fit component: 30% of combined score  
- Location component: 20% of combined score

## Ideal Client Profile (as defined by user)
- Employee count: 50-200 employees
- Revenue: $1M-$10M ARR
- Funding stage: Seed or Series A
- Location: Preferred metros (Twin Cities, Las Vegas, Orlando, Dallas, OKC) but open nationwide
- State match gets 0.5 location fit score

## Cron Job Schedule
- Discovery + Enrichment: Every 8 hours
- Daily Report: 9:00 AM daily

## Separation from Other Systems
This pipeline uses `ecosystem_central.db` and is completely separate from:
- MLM/health ecosystems (`people_unified.db`, `oliabo_leads`, etc.)
- AnythingLLM workspaces
- Other enrichment pipelines (MSV, Vera, Holehe, etc.)

## Validation Results (Test Data)
With 5 test companies, the pipeline correctly:
- Enriched all companies with employee/revenue/funding estimates
- Calculated location fit scores correctly (1.0 for exact metro, 0.5 for state)
- Flagged all test companies as ideal targets (within preferred bands)
- Generated proper combined scores for prioritization