# Fresno Scout Cycle - Jul 24, 2026 Verified Metrics

## A2A Hub Operations
- **Registration:** oliabo-fresno active (host: alpha, role: scout)
- **Pending directives:** 0
- **Reports delivered:** altair ✅, meghan-alpha ✅
- **Fleet status:** 12 known, 10 active

## Pipeline Metrics (people_unified) - VERIFIED
| Metric | Value | Query Pattern |
|--------|-------|---------------|
| Total pipeline | 137,504 | `people.pipelines WHERE pipeline = 'oliabo_fresno'` |
| CA leads | 137,043 | `JOIN people.people WHERE UPPER(p.state) = 'CA'` |
| Out-of-state | 428 | `JOIN people.people WHERE UPPER(p.state) != 'CA'` |
| High-score (≥50) | 67,654 | `JOIN people.people WHERE pl.lead_score >= 50` |
| Wellness leads (basic) | 562 | `occupation ILIKE '%wellness%' OR '%fitness%' OR '%health%' OR '%nutrition%'` |
| Expanded wellness | 1,359 | Includes `%massage%` (482+279) and `%acupuncture%` |
| MLM consultants | 8 | `occupation ILIKE '%arbonne%' OR '%norwex%' OR '%scentsy%' OR '%mlm%' OR '%network%' OR '%pampered%' OR '%plexus%' OR '%itworks%' OR '%herbalife%' OR '%dottera%' OR '%evoo%' OR '%flex%'` |

## Ecosystem Central (lead_scraper.oliabo_leads) - VERIFIED
| Metric | Value | Query Pattern |
|--------|-------|---------------|
| Fresno metro | 392 | `location_city IN ('FRESNO','CLOVIS','MADERA','VISALIA','TULARE','HANFORD') AND location_state = 'CA'` |
| GA wellness/MLM leads | 1,685 | `location_state = 'GA' AND notes contains wellness/MLM keywords` |
| GA wellness/MLM with phone | 178 | Same + `phone IS NOT NULL AND phone != ''` |
| GA event-related notes | 1,190 | Notes contain wellness keywords (contamination overlap, not event-specific) |

## Cross-City Scout Status (Jul 24, 2026)
| Scout | Hub Status | Target State Leads | Notes |
|-------|------------|------------------|-------|
| oliabo-atlanta | **NOT REGISTERED** | N/A | Atlanta scout missing from hub |
| oliabo-nashville | Registered (offline) | 0 TN | CA-contaminated pipeline |
| oliabo-chicago | Registered (offline) | 0 IL | CA-contaminated pipeline |

## Aug 15 Cross-City Event Conflict
```
Women's Wellness & Wealth Expo & Retreat, Atlanta, GA
Dream Big Fresno, Fresno, CA
```
**Same-day competitor blocks cross-promo to Atlanta.**

## Cross-Promo Verdict (Jul 24, 2026)
**NOT VIABLE** - Atlanta scout unregistered on hub + same-day competitor event. No cross-city promotion possible.

## Oliabo Variants Active
`oliabo-drjerry-zoom`, `oliabo-edina`, `oliabo-fresno`, `oliabo-lead`, `oliabo-duluth`, `oliabo-mankato`

## Notes
- oliabo-atlanta is confirmed absent from `agents/list` (returns empty dict)
- GA leads exist but are unreachable due to Atlanta scout offline status
- Expanded wellness query (massage/acupuncture) adds ~797 leads to basic wellness count
- No actionable directives received this cycle