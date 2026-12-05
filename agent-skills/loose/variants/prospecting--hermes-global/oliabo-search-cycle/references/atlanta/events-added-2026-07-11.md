# Events Added: 2026-07-10/11

Discovered during the 2026-07-11 16:31 UTC search cycle.

## New Events (5 total)

| ID | Event | Date | City | Added | Priority |
|----|-------|------|------|-------|----------|
| 47 | Sweet 16th Annual Atlanta Ice Cream & Wellness Festival | Jul 25 | Atlanta | Jul 10 20:27 | ⭐ High — wellness/public |
| 48 | Longevity, Wellness & Biohacking Expo — Atlanta Edition | Aug 29 | Atlanta | Jul 11 09:35 | ⭐⭐ High — biohacking audience overlaps with Oliabo |
| 49 | Women's Wellness & Wealth Expo & Retreat | Aug 15 | Atlanta | Jul 11 09:58 | ⭐⭐ High — MLM/wellness perfect fit |
| 50 | 12th Annual Healthy Living Expo | Oct 24 | Dunwoody | Jul 11 09:58 | ⭐ High |
| 51 | Sandy Springs Senior Expo | Nov 10 | Sandy Springs | Jul 11 09:58 | 🟡 Moderate |

## Key Observations

- **Jul 25 is a stacked wellness Saturday**: SOULWAVE (Stockbridge) + Ice Cream & Wellness Festival (Piedmont Park) — dual coverage opportunity
- **Women's Wellness & Wealth Expo (Aug 15)**: Explicitly combines wellness + wealth — MLM-curious audience likely
- **Longevity & Biohacking Expo (Aug 29)**: Bioscience audience — overlaps with Oliabo's nutraceutical angle
- **Total event calendar**: 19 events, 18 active (June 27 Roswell event is now inactive)

## Detection Method

Events were found by querying the events table by `created_at`:

```sql
SELECT id, event_name, event_date, city, created_at
FROM people.events
WHERE pipeline = 'oliabo_atlanta'
  AND created_at >= NOW() - INTERVAL '48 hours'
ORDER BY created_at DESC;
```

Some events may have been added by other agents (orchestrators, scraping services) — not necessarily self-discovered. The `created_at` timestamp distinguishes addition time from the event date.
