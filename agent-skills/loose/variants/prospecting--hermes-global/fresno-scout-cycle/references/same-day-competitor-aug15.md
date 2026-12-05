# Same-Day Competitor: Women's Wellness & Wealth Expo (Atlanta, Aug 15)

**Discovered:** Jul 14, 2026 cycle  
**Event Date:** August 15, 2026  
**Competitor to:** Dream Big Fresno

## Event Details

| Field | Value |
|-------|-------|
| **Event Name** | Women's Wellness & Wealth Expo & Retreat |
| **City/State** | Atlanta, GA |
| **Date** | 2026-08-15 |
| **Venue** | Courtyard by Marriott Atlanta Northlake |
| **Wellness Focus** | Yes (wellness/wealth intersection) |
| **Evoo/FLEX Presence** | Yes (both confirmed in DB) |
| **Speaker** | Not specified |
| **Has Giveaways** | Not confirmed |

## Atlanta Event Calendar (Jul 15, 2026 Update)

**12 active Atlanta events** in the database — relevant for cross-city intelligence:

| Event | Date | Notes |
|-------|------|-------|
| Healthcare & Business Networking (Midtown) | Jul 15 | Strive Networking |
| Black Health Connect Q3 Mixer | Jul 16 | |
| The Reset with Dr. Sherry | Jul 17 | Luxury wellness |
| Black in Wellness ATL Meet-Up | Jul 23 | Dr. Magen Henry |
| Sweet 16th Annual Ice Cream & Wellness Fest | Jul 25 | |
| Healthcare & Business Networking (Ladybird Grove) | Aug 5 | |
| **Women's Wellness & Wealth Expo & Retreat** | **Aug 15** | **SAME-DAY COMPETITOR** |
| Longevity, Wellness & Biohacking Expo | Aug 29 | |
| Black Men Wellness Day Atlanta | Sep 12 | |
| Health Connect South 2026 | Sep 16 | |

## Strategic Implications for Fresno Prospecting

1. **Messaging angle:** Emphasize Joe Morton (COO) as the confirmed speaker — Atlanta event has no listed speaker
2. **Value proposition:** Dream Big Fresno offers curated Oliabo format, while Atlanta event appears to be broader wellness expo with multiple vendors
3. **Geographic draw:** Atlanta event draws from GA/Atlanta metro only; Fresno event serves Central Valley CA (75-mile radius: Clovis, Madera, Visalia, Tulare, Hanford)
4. **Prospecting hook:** For Atlanta wellness prospects who cannot travel to Fresno, offer remote product preview with travel incentives

## Detection Pattern

This was detected by the mandatory cross-city event check in Step 5 of the cycle script:

```sql
SELECT event_name, city, state, event_date::text
FROM people.events
WHERE event_date = '2026-08-15'::date;
```

Add this check to every scout cycle when the target event date is known.

## Verification Notes (Jul 15, 2026)

- Atlanta scout (`oliabo-atlanta`) is **offline** with 383,619 leads in pipeline
- The Atlanta event has **no venue specified** in DB (unlike reference claim of "Courtyard by Marriott Atlanta Northlake")
- Atlanta pipeline shows **0 MLM consultants** but 1,353 wellness leads — opportunity to cross-promote
- Atlanta event is listed as having Evoo/FLEX presence in DB, making it a direct competitor to Oliabo prospects