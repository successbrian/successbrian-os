# Nashville Event Check — Scout Rename Context (Updated Jul 19, 2026)

## Scout Rename Status

**oliabo-fresno** was formerly **oliabo-nashville** (as noted in session header: "Oliabo Fresno Scout (formerly Nashville)").

The Nashville scout still exists on the hub (currently OFFLINE):
- `oliabo-nashville`: host=k11-alpha, role=city-scout, status=offline, **pipeline = 0** (no active leads)
- `oliao-nashville`: host=oliabo-nashville, role=name-variant (typo variant claimed)

**No Dream Big Nashville event exists in the database.** Nashville-related events in the database are unrelated enrichment entries:
- "HoneyFire BBQ Enrichment" (Jul 9, 2026) — competitor seeding
- "BBQ Directory Sources Logged" (Jul 9, 2026) — directory research  
- "Taco Directory Sources Logged" (Jul 9, 2026) — directory research

These are NOT Oliabo MLM events and should NOT be confused with Dream Big Nashville.

## July 19, 2026 Cycle Findings

| Metric | Value |
|--------|-------|
**oliabo-nashville pipeline | 0 leads (scout OFFLINE, host=k11-alpha, role=city-scout) |**
**| TN contamination in Fresno pipeline | 25 records (up from 24, includes npi_nashville source) |**
| oliabo-fresno pipeline | 111,225 leads |
| Nashville events on Aug 15 | **NONE** (only BBQ enrichment on Jul 9) |
| Aug 15 competitor | Women's Wellness & Wealth Expo (Atlanta, GA) |

**Conclusion:** Nashville scout is offline with no actionable lead data. No directives received. Focus remains on Fresno pipeline.

## Cross-City Intelligence Pattern

When checking for events in other cities (Step 5 of cycle pattern), the query should:

```sql
SELECT event_name, city, state, event_date::text, speaker
FROM people.events
WHERE is_active = true 
  AND event_date BETWEEN CURRENT_DATE AND CURRENT_DATE + INTERVAL '60 days';
```

**Key finding (Jul 14, 2026):** Women's Wellness & Wealth Expo (Atlanta, Aug 15) falls on the SAME DATE as Dream Big Fresno — confirmed competitor event for prospecting strategy.