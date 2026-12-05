# Atlanta Oliabo Event Calendar

Snapshot of the `people.events` table filtered to `pipeline = 'oliabo_atlanta'` as of **2026-07-13 14:32 UTC**.

## Event Roster (20 Active + 1 Past)

| ID | Event Name | Date | Location | Status |
|----|-----------|------|----------|--------|
| 4 | Oliabo Roswell GA | 2026-06-27 | Roswell, GA | ❌ Completed |
| 35 | Healthcare & Business Networking — Midtown (Strive) | 2026-07-15 | Atlanta, GA | ✅ Active |
| 30 | Black Health Connect Q3 Mixer | 2026-07-16 | Atlanta, GA | ✅ Active |
| 29 | The Reset with Dr. Sherry: A Luxury Wellness Experience | 2026-07-17 | Atlanta, GA | ✅ Active |
| 34 | Lee Haney Games 2026 | 2026-07-18 | College Park, GA | ✅ Active |
| 37 | Black in Wellness ATL Meet-Up | 2026-07-23 | Atlanta, GA | ✅ Active |
| 47 | Sweet 16th Annual Atlanta Ice Cream & Wellness Festival | 2026-07-25 | Atlanta, GA | ✅ Active |
| 28 | SOULWAVE Music & Wellness Festival | 2026-07-25 | Stockbridge, GA | ✅ Active |
| 27 | SCW Atlanta MANIA Fitness Pro Convention | 2026-07-31 | Buckhead, GA | ✅ Active |
| 36 | Healthcare & Business Networking — Ladybird Grove (Strive) | 2026-08-05 | Atlanta, GA | ✅ Active |
| 49 | Women's Wellness & Wealth Expo & Retreat | 2026-08-15 | Atlanta, GA | ✅ Active |
| 48 | Longevity, Wellness & Biohacking Expo — Atlanta Edition | 2026-08-29 | Atlanta, GA | ✅ Active |
| 33 | Black Men Wellness Day Atlanta 2026 | 2026-09-12 | Atlanta, GA | ✅ Active |
| — | Eben Ezer French SDA Community Health Fair | 2026-09-13 | Atlanta, GA | ✅ Active |
| 32 | Health Connect South 2026 Annual Gathering | 2026-09-16 | Atlanta, GA | ✅ Active |
| 31 | BioFest Atlanta | 2026-09-18 | Stone Mountain, GA | ✅ Active |
| 39 | Runningman Festival 2026 | 2026-09-18 | Rome, GA | ✅ Active |
| 38 | Community Wellness Day — Newnan | 2026-10-10 | Newnan, GA | ✅ Active |
| 52 | FitLife EXPO — 6th Annual | 2026-10-11 | Alpharetta, GA | ✅ Active |
| 50 | 12th Annual Healthy Living Expo | **2026-10-31** ✅ | **Perimeter Mall, Atlanta** ✅ | ✅ Active |
| 51 | Sandy Springs Senior Expo | 2026-11-10 | Sandy Springs, GA | ✅ Active |

**Notes:**
- FitLife EXPO (id=52) added to DB Cycle 99 (Jul 12)
- Healthy Living Expo discrepancy **resolved** — DB now matches Eventbrite: **Oct 31, Perimeter Mall, Atlanta** (was Oct 24, Dunwoody/TBD)
- Eben Ezer Health Fair added to DB between Jul 12–13 (was listed as pending insertion)

## Query Reference

```sql
SELECT id, event_name, event_date, city, state, is_active
FROM people.events
WHERE pipeline = 'oliabo_atlanta'
ORDER BY event_date;
```

## Prospecting Windows

The **Jul 15–18 cluster** (Midtown networking → Black Health Connect → Dr. Sherry → Lee Haney Games) is the tightest concentration of health/wellness events in the current calendar — four events in four days across central Atlanta metro. High-value prospecting window.

The **Jul 25 doubleheader** (Ice Cream & Wellness Festival + SOULWAVE Music & Wellness) offers two events on the same day at different locations (Atlanta + Stockbridge), useful for team splitting.

The **Aug 15 Women's Wellness & Wealth Expo** at Tucker is a strong MLM-curious demographic — couples wealth + wellness explicitly.

The **Oct 11 FitLife EXPO** at Alpharetta City Center is high-income suburban health audience — ideal Oliabo booth opportunity (6th annual, 50+ vendors, free admission).

## Notes

- The June 27 Oliabo Roswell event is the only past event; 20 others remain active.
- No new Oliabo-hosted events have been added since Roswell — all active events are third-party wellness/fitness/networking events.
- Pipeline contact count: **420,038** (all `suspect` status, unenriched). Coverage: 41,266 email (9.8%), 153,619 sent.
