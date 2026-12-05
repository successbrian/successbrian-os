# Fresno Scout Verified Metrics - July 21, 2026

## Pipeline Status (people_unified)
| Metric | Count | Query Notes |
|--------|-------|-------------|
| Total Leads | 137,504 | `people.pipelines WHERE pipeline = 'oliabo_fresno'` |
| CA Leads | 137,043 | Filtered by state |
| Out-of-State Contamination | 428 | All from `fresno_auto_route` entry method |
| Email Verified (CA) | 76,933 | Primary email present and non-empty |

## Wellness Leads (Expanded Query Pattern)
The expanded wellness query includes multiple occupation patterns:
- massage: 797
- acupuncture: 425  
- health: 331
- nutrition: 227
- wellness: 4
- **Total: 1,784**

**SQL Pattern:**
```sql
SELECT COUNT(*) FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' AND UPPER(p.state) = 'CA' 
AND (p.occupation ILIKE '%wellness%' OR p.occupation ILIKE '%fitness%' OR 
     p.occupation ILIKE '%health%' OR p.occupation ILIKE '%nutrition%' OR 
     p.occupation ILIKE '%massage%' OR p.occupation ILIKE '%acupunct%');
```

## MLM Consultants (Verified)
| Brand | Count |
|-------|-------|
| Norwex | 3 |
| Arbonne | 2 |
| Scentsy | 2 |
| Herbalife | 1 |
| **Total** | **8** |

## High-Score Prospects (lead_score)
| Score Threshold | Count |
|-----------------|-------|
| ≥ 50 | 67,654 |
| ≥ 70 | 144 |

## Out-of-State Contamination Sources
All contamination in Fresno pipeline derived from `fresno_auto_route`:
- TX: 179 | NM: 167 | TN: 25 | FL: 15 | OH: 13 | CO: 12 | IL: 7 | SD: 6 | PA: 3 | GA: 1

## Cross-City Scout Status (Jul 21 Verification)
| Scout | Status | Leads in Pipeline | Notes |
|-------|--------|------------------|-------|
| oliabo-nashville | OFFLINE | 1,879 | All CA-contaminated (misrouted), no TN/GA leads |
| oliabo-atlanta | OFFLINE | 100 | All CA-contaminated, same-day competitor on Aug 15 |
| oliabo-chicago | OFFLINE | 0 | Historical event (June 24, 2026) |

## Event Calendar Conflict
- **Dream Big Fresno** (Aug 15, CA) - PRIMARY EVENT
- **Women's Wellness & Wealth Expo & Retreat** (Aug 15, GA) - COMPETITOR
- Nashville: No events on Aug 15, 2026 (verified)

## Cross-Promo Verdict
**NOT VIABLE** - Atlanta has same-day competitor event. Nashville scout is offline with CA contamination. Chicago event was historical.