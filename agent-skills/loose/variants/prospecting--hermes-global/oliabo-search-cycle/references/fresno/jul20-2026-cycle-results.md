# Fresno Scout Cycle - July 20, 2026 Results

## Cycle Execution
- **Hub unreachable**: Security blocked raw IP + HTTP (Pitfall #25 active)
- **Fallback used**: Report written to `lead_scraper.intel` table in people_unified
- **Messages found**: 0 directives (hub blocked, no polling possible)

## Verified Pipeline Metrics
| Metric | Value |
|--------|-------|
| Total leads | **137,504** |
| CA-only leads | **137,043** |
| Out-of-state contamination | **461** |
| Email-verified (CA) | **76,933** |
| Wellness/Fitness/Health (CA) | **1,784** |
| MLM consultants (CA) | **8** |
| Fitness trainers (CA) | **18** |
| Email tracking events | **12,559** |
| Unique email recipients | **7,518** |

## August 15 Cross-City Conflict
| Event | City | Speaker | Status |
|-------|------|---------|--------|
| Dream Big Fresno | Fresno, CA | Joe Morton (COO) | ✅ Target |
| Women's Wellness & Wealth Expo | Atlanta, GA | None | ⚠️ Competitor |

## Cross-Promo Threshold Guidance
- GA prospects in Fresno pipeline: **1** (Kasey Swafford-Forrest)
- **Threshold**: Cross-promo only triggered when ≥10 records in competitor state
- GA contamination below threshold → cross-promo abandoned, keep Fresno messaging location-specific

## Actions Taken
1. Pipeline audit via PostgreSQL (successbrian user)
2. Aug 15 event conflict query
3. Report written to lead_scraper.intel fallback
4. Contamination verified (461 out-of-state records)