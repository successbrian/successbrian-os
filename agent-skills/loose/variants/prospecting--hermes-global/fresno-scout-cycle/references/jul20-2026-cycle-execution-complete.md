# Fresno Scout Cycle - July 20, 2026 Complete Execution

## Execution Summary
- **Date**: July 20, 2026
- **Agent**: oliabo-fresno
- **Hub status**: 17 known agents, 7-8 active (stable registration)
- **Messages pending**: 0

## verified Metrics

### Pipeline (oliabo_fresno)
| Metric | Count |
|--------|-------|
| Total leads | 137,504 |
| CA leads | 137,043 |
| Out-of-state contamination | 428 |
| Wellness leads (basic: wellness+fitness+health+nutrition) | 562 |
| Wellness leads (expanded: +massage+acupuncture) | 1,784 |
| MLM consultants (CA) | 8 |
| High-score prospects (≥50) | 67,654 |
| Email verified (CA) | 76,933 |

### Wellness Query Variants (Key Finding)
The wellness count has two interpretations depending on occupation filters:

**Basic wellness query** (wellness + fitness + health + nutrition):
```sql
SELECT COUNT(*) FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
  AND UPPER(p.state) = 'CA' 
  AND (p.occupation ILIKE '%wellness%' OR p.occupation ILIKE '%fitness%' 
       OR p.occupation ILIKE '%health%' OR p.occupation ILIKE '%nutrition%');
```
Result: **562**

**Expanded wellness query** (includes massage + acupuncture):
```sql
SELECT COUNT(*) FROM people.people p 
JOIN people.pipelines pl ON p.id = pl.person_id 
WHERE pl.pipeline = 'oliabo_fresno' 
  AND UPPER(p.state) = 'CA' 
  AND (p.occupation ILIKE '%wellness%' OR p.occupation ILIKE '%fitness%' 
       OR p.occupation ILIKE '%health%' OR p.occupation ILIKE '%nutrition%'
       OR p.occupation ILIKE '%massage%' OR p.occupation ILIKE '%acupunct%');
```
Result: **1,784**

Breakdown:
- wellness only: 4
- health only: 335
- nutrition only: 227
- massage only: 797
- acupuncture only: 425

### Ecosystem Central
| Query | Result |
|-------|--------|
| Fresno metro (6 cities, CA) | 392 leads (390 phone-only) |
| GA wellness/MLM records | 1,663 (available for cross-promo intel) |

### Cross-City Chicago Intel
- oliabo-chicago pipeline: **2,294** (not 0 as previously documented)
- Chicago OOS in Fresno pipeline: 7 IL leads (geographic mislabelings)
- August 2026 Chicago events: None found

### Out-of-State Contamination Sources
| State | Count |
|-------|-------|
| TX | 179 |
| NM | 167 |
| TN | 25 |
| FL | 15 |
| OH | 13 |
| CO | 12 |
| IL | 7 |
| SD | 6 |
| PA | 3 |
| GA | 1 |

All 428 OOS records source from `fresno_auto_route`.

## Cross-Promo Verdict
NOT VIABLE for any city:
- Atlanta: OFFLINE scout, competitor event same day (Women's Wellness & Wealth Expo)
- Nashville: OFFLINE scout, no Aug 15 event exists
- Chicago: OFFLINE scout, no Aug 15 event exists