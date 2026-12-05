# Eventbrite 404 Fallback Protocol

## Discovery (Jul 7, 2026)

While verifying the Atlanta event calendar, the Black in Wellness ATL Meet-Up
(Jul 23) was found to have a stale Eventbrite URL. Previous cycles had flagged
it as ⚠️ (unconfirmed) based on the Eventbrite 404. Direct inspection of the
organizer's own website (chirojunky.com/events) revealed the event was alive
and well — it was hosted on Squarespace, not Eventbrite.

## The Pattern

Wellness MLM-aligned events in Atlanta are frequently organized by small
practices (chiropractors, yoga studios, bodyworkers) who maintain their own
Squarespace or WordPress websites. These sites often have:

- A `/events` page listing all upcoming events
- Their own ticket store (Squarespace Commerce, WooCommerce, etc.)
- A secondary Eventbrite listing that may expire or be removed

**A 404 on Eventbrite means the Eventbrite listing expired — NOT that the
event is cancelled.** The organizer's own site is the authoritative source.

## When to Apply This Protocol

Apply when ALL of these are true:
1. The event was previously confirmed active (not speculative)
2. The primary ticket URL (Eventbrite/SimpleTix/UNATION) returns 404
3. You know the organizer name (from prior cycle data)
4. The event is within 30 days of its date

## Protocol Steps

```
1. Extract organizer name from prior cycle data (e.g. "ChiroJunky, LLC")
2. Search: site:<organizer-website> events  →  OR  google: "<org name> events"
3. curl -sL -H "User-Agent: Mozilla/5.0" <organizer-site>/events
4. If Squarespace: look for eventlist-section in HTML, grep for datetime
5. If WordPress: look for the_events_calendar or tribe_events in HTML
6. Confirm matching event name + date + venue
7. If found: INSERT/UPDATE in people.events with the organizer's site URL
8. If NOT found after 2+ cycles: proceed with lifecycle downgrade
```

## Case Study: Black in Wellness ATL Meet-Up

| Detail | Value |
|--------|-------|
| Event name | Black in Wellness ATL Meet-Up |
| Date | Thursday, July 23, 2026 |
| Time | 5:30-7:30 PM (21:30-23:30 UTC) |
| Venue | Dr. Scofflaw's at The Works, 214 Chattahoochee Row NW, Atlanta, GA 30318 |
| Organizer | ChiroJunky, LLC (Dr. Magen Henry, DC) |
| Organizer site | chirojunky.com/events |
| Ticket prices | Chiropractors: $18 (limit 10); Non-chiropractors: $12 (limit 25) |
| Ticket platform | Squarespace Commerce (not Eventbrite) |
| Prior issue | Eventbrite URL gone 404 → flagged ⚠️ for 2+ cycles |
| Resolution | Checked chirojunky.com/events → event confirmed active |
| Oliabo relevance | Moderate-High — attracts Black holistic health professionals |

## Oliabo Prospecting Angle

The Black in Wellness ATL Meet-Up targets exactly the right demographic:
- Holistic health and wellness professionals
- Chiropractors, nutritionists, mental health practitioners, bodyworkers
- Wellness entrepreneurs building referral networks
- Black professionals in health — Oliabo-aligned demographics

Registration data collected includes: name, email, phone, business name,
profession/specialty, Instagram/website — all useful for pipeline enrichment.

## Reference

See `atlanta-search-cycle` SKILL.md section "🆕 Eventbrite 404 Fallback"
for the inline version of this protocol.
