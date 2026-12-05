# Fresno Scout Cycle - Jul 21, 2026 Verified Metrics

## A2A Hub Operations
- **Registration:** oliabo-fresno active (host: alpha, role: scout)
- **Pending directives:** 0
- **Reports delivered:** altair ✅, meghan-alpha ✅

## Pipeline Metrics (people_unified) - VERIFIED
| Metric | Value | Query Pattern |
|--------|-------|---------------|
| Total pipeline | 137,504 | `people.pipelines WHERE pipeline = 'oliabo_fresno'` |
| CA leads | 137,043 | `JOIN people.people WHERE p.state = 'CA'` |
| Out-of-state | 428 | `JOIN people.people WHERE p.state != 'CA'` |
| High-score (≥50) | 6,120 | `JOIN people.people WHERE p.lead_score >= 50` |
| Wellness leads | 1,028 | `occupation ILIKE '%wellness%' OR '%nutrition%' OR '%fitness%' OR '%massage%' OR '%acupuncture%'` |
| MLM consultants | 6 | `occupation ILIKE '%mlm%' OR '%network%' OR '%independent%'` |
| Primary email | 76,933 | `JOIN people.people WHERE p.primary_email IS NOT NULL AND p.primary_email != ''` |

## Ecosystem Central (lead_scraper.oliabo_leads) - VERIFIED
| Metric | Value | Query Pattern |
|--------|-------|---------------|
| Fresno metro | 156 | `location_city ILIKE '%fresno%' AND location_state = 'CA'` |
| GA leads | 2,683 | `location_state = 'GA'` |

## Cross-City Scout Status (Jul 21, 2026)
| Scout | Pipeline Size | Location Match | Notes |
|-------|---------------|----------------|-------|
| oliabo-atlanta | 100 | All CA | Registered but offline, 0 GA leads |
| oliabo-nashville | 1,879 | All CA | Registered but offline, 0 TN leads |
| oliabo-chicago | 2,294 | All CA | Registered but offline, 0 IL leads |

## Aug 15 Cross-City Event Conflict
```
Women's Wellness & Wealth Expo & Retreat, Atlanta, GA
Dream Big Fresno, Fresno, CA
```
**Same-day competitor blocks cross-promo to Atlanta.**

## Cross-Promo Verdict
NOT VIABLE - Same-day competitor in Atlanta on Aug 15. All cross-city scouts have CA-contaminated pipelines with zero actionable leads for their target states.