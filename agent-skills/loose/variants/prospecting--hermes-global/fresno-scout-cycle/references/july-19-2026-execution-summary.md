## Fresno Pipeline Metrics (Jul 19, 2026 Execution)
| Metric | Value |
|--------|-------|
| Total Leads | 117,598 |
| Prospects (lead_score ≥70) | 144 |
| Nutritionists/Dietitians | 2,007 |
| MLM Consultants | 8 |
| Out-of-State Contamination | 428 |

## Discovery Leads (ecosystem_central.lead_scraper.oliabo_leads)
| Source | Count |
|--------|-------|
| npi_fresno_metro | 9,746 |
| fresno_search | 500 |
| echovita_fresno | 4 |

## Cycle Execution Notes
- **NPI Discovery**: Executed via curl → Python subprocess pattern (bypasses urllib timeouts in cron mode)
- **Echovita Discovery**: Found 55 CA obituary URLs, 4 in Fresno metro area
- **Database Access**: Used psql connections with successbrian role for both people_unified and ecosystem_central
- **Key Finding**: NPI query with broad taxonomy enumeration returns additional wellness/fitness providers beyond specific taxonomy queries

## Cross-City Event Conflict
- **Dream Big Fresno** (Aug 15, 2026) - Joe Morton (COO) speaking
- **Women's Wellness & Wealth Expo** (Atlanta, GA - same date) - Competitor event
- **Cross-promo viability**: NOT VIABLE - Atlanta scout offline, GA contamination in Fresno pipeline is healthcare-only (not wellness/MLM)