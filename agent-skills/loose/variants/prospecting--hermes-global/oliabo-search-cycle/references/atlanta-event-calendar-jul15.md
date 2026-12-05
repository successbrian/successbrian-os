# Atlanta Event Calendar — July 15, 2026

**Context:** Fresno scout cycle detected same-day conflict; full Atlanta calendar mapped for cross-city intelligence.

## Full Active Atlanta Calendar

Query used:
```sql
SELECT event_name, city, state, event_date::text, speaker, has_giveaways 
FROM people.events 
WHERE city ILIKE '%atlanta%' AND is_active = true 
ORDER BY event_date;
```

**Results: 12 active Atlanta events**

| Event Name | Date | Speaker | Giveaways |
|------------|------|---------|-----------|
| Healthcare & Business Networking — Midtown (Strive) | 2026-07-15 | Strive Networking | f |
| Black Health Connect Q3 Mixer | 2026-07-16 | Black Health Connect | f |
| The Reset with Dr. Sherry: A Luxury Wellness Experience | 2026-07-17 | Dr. Sherry Blake | f |
| Black in Wellness ATL Meet-Up | 2026-07-23 | ChiroJunky, LLC (Dr. Magen Henry) | f |
| Sweet 16th Annual Atlanta Ice Cream & Wellness Festival | 2026-07-25 | (none) | f |
| Healthcare & Business Networking — Ladybird Grove (Strive) | 2026-08-05 | Strive Networking | f |
| **Women's Wellness & Wealth Expo & Retreat** | **2026-08-15** | (none) | f |
| Longevity, Wellness & Biohacking Expo — Atlanta Edition | 2026-08-29 | (none) | f |
| Black Men Wellness Day Atlanta 2026 | 2026-09-12 | African American Male Wellness Agency | f |
| Eben Ezer French SDA Community Health Fair | 2026-09-13 | (none) | f |
| Health Connect South 2026 Annual Gathering | 2026-09-16 | Health Connect South | f |
| 12th Annual Healthy Living Expo | 2026-10-31 | (none) | f |

## Conflict Analysis

**Critical Conflict:** Women's Wellness & Wealth Expo (Aug 15, Atlanta) vs Dream Big Fresno (Aug 15, Fresno)

| Factor | Atlanta Event | Fresno Event |
|--------|--------------|--------------|
| Speaker | Not listed | Joe Morton (COO) ✅ |
| Giveaways | Not confirmed | Not confirmed |
| EVOO/FLEX | Confirmed in DB | Confirmed in DB |
| Geographic Draw | Atlanta metro | Fresno metro (75mi radius) |
| Prospecting Window | One day | Event date only |

## Scout Action

When the Atlanta event comes up in cycle queries:
1. **Cross-reference Aug 15** — Flag as same-day competitor
2. **Messaging advantage** — Emphasize Joe Morton as confirmed speaker (Atlanta has no speaker)
3. **Prospecting hook** — "Can't make Atlanta? Remote preview with travel incentives"