### Extended Query Pattern (Jul 19-20, 2026)

To verify cross-city events on the same date:
```sql
-- Check for any Aug 15 events
SELECT event_name, event_date, city, state, venue 
FROM people.events 
WHERE event_date = '2026-08-15';

-- Verify specific city has events in a date range
SELECT event_name, event_date, city, state 
FROM people.events 
WHERE (state = 'GA' OR city ILIKE '%atlanta%') 
  AND event_date >= '2026-08-01'::date 
  AND event_date <= '2026-08-31'::date;
```

## Verified Findings

### July 19, 2026 Check
| Scout | Hub Status | Leads | Aug 15 Event |
|-------|------------|-------|--------------|
| oliabo-fresno | Active | 137,504 | Dream Big Fresno |
| oliabo-nashville | Offline | 0 | **None** |
| oliabo-atlanta | Offline | 0 | **None** - completed Jun 11 |
| oliabo-chicago | Offline | 0 | **None** - last event Jun 24 |

### July 20, 2026 Update - Atlanta Has Aug 15 Event
| Scout | Hub Status | Leads | Aug 15 Event |
|-------|------------|-------|--------------|
| oliabo-fresno | Active | 137,504 | Dream Big Fresno |
| oliabo-nashville | Offline | 0 | **None** - completed Jun 26 |
| oliabo-atlanta | Offline | 0 | **Women's Wellness & Wealth Expo & Retreat** (competitor) |
| oliabo-chicago | Offline | 0 | **None** - completed Jun 24 |

## Strategic Impact

### Atlanta - NOT Viable for Cross-Promo
- Event on same day (Aug 15) → Market competition
- Contamination in Fresno pipeline: 1 GA record (Registered Nurse, non-wellness/MLM)
- Threshold check: ≥10 wellness/MLM leads required → **FAILED** (only 1)

### Nashville - NOT Viable
- Scout offline
- No Aug 15 event exists in TN
- Last event: Jun 26 (Oliabo Brentwood TN)

### Chicago - NOT Viable
- Scout offline
- Last event: Jun 24, 2026 (Oliabo Chicago)
- Contamination: 7 IL records in Fresno pipeline
- Speaker overlap: Joe Morton spoke at Chicago, will speak at Fresno (format blueprint applies)

## Joe Morton Event History
```
Oliabo Chicago        2026-06-24  Chicago, IL    (completed)
Oliabo Brentwood TN   2026-06-26  Brentwood, TN  (completed)
Oliabo Roswell GA     2026-06-27  Roswell, GA    (completed)
Oliabo Edina SPECIAL  2026-07-09  Edina, MN      (completed)
Dream Big Fresno      2026-08-15  Fresno, CA     (TARGET EVENT)
```