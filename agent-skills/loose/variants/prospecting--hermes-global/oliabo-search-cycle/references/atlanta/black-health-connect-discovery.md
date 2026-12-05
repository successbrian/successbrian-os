# Black Health Connect Q3 Mixer — Event Discovery Reference

Discovered: Jul 5, 2026 19:30 UTC cycle

## Event Details

| Field | Value |
|-------|-------|
| **Name** | Black Health Connect \| Bridging Healthcare Communities: Atlanta - Q3 Mixer |
| **Date** | Thursday, July 16, 2026 • 5:00 PM – 10:00 PM ET |
| **Venue** | Retreat by TGS, 1115 Howell Mill Road, Atlanta, GA 30318 |
| **Tickets** | $17.85 – $23.18 (Eventbrite, no refunds) |
| **Organizer** | Black Health Connect — nation's largest interdisciplinary network of professionals in the healthcare ecosystem (40K+ members, 24 markets, 4 countries) |
| **Format** | Networking mixer: 5-6 PM doors/early networking, 6-9 PM main mixer, 9 PM+ social hour |
| **Dress code** | Smart casual to Business Casual |
| **Age** | 21+ |
| **Category** | Health → Medical (Eventbrite taxonomy) |
| **Oliabo Relevance** | Moderate — corporate/professional healthcare networking. Not consumer wellness but attracts health entrepreneurs, physicians, nurses, hospital administrators who could be Oliabo targets. |

## Discovery Method

1. Broad search: `web_search("Atlanta health wellness events July August 2026")` — returned an allevents.in snippet mentioning "Black Health Connect \| Bridging Healthcare Communities: Atlanta - Q3 Mixer is happening on Thu 16 Jul 2026 from 5:00 PM onwards at Retreat by TGS, Atlanta"
2. Follow-up search: `web_search("\"Black Health Connect\" Atlanta \"Q3\" mixer 2026 details tickets")` — returned Eventbrite listing
3. Full details extracted via `curl` (not `web_extract` which was unavailable due to DDGS backend):
   ```
   curl -sL --max-time 10 "https://www.eventbrite.com/e/...tickets-1988348416639"
   ```

## Eventbrite JSON-LD Schema

The page embeds a `SocialEvent` schema.org JSON-LD block with:

```json
{
  "@context": "https://schema.org",
  "@type": "SocialEvent",
  "name": "Black Health Connect | Bridging Healthcare Communities: Atlanta - Q3 Mixer",
  "description": "COMING TOGETHER TODAY FOR A MORE SUCCESSFUL TOMORROW.",
  "eventStatus": "https://schema.org/EventScheduled",
  "location": {
    "@type": "Place",
    "name": "Retreat by TGS",
    "address": {
      "streetAddress": "1115 Howell Mill Road, Atlanta, GA 30318"
    }
  },
  "organizer": {
    "@type": "Organization",
    "name": "Black Health Connect"
  },
  "startDate": "2026-07-16T17:00:00-04:00",
  "endDate": "2026-07-16T22:00:00-04:00",
  "offers": [{
    "@type": "AggregateOffer",
    "lowPrice": "17.85",
    "highPrice": "23.18",
    "priceCurrency": "USD",
    "availability": "InStock"
  }]
}
```

Key fields for scraping: `eventStatus`, `startDate`/`endDate`, `location.name`, `organizer.name`, `offers[0].lowPrice`/`highPrice`.

## Audience Profile

"Entrepreneurs. Physicians. Pharmacists. Nurses. Public health leaders. Lobbyist. Healthcare entrepreneurs. Hospital administrators. Pharma and health tech professionals."

This is a **healthcare professional networking** event, not a consumer wellness event. Less directly Oliabo-relevant than BioFest or Black in Wellness Meet-Up, but worth noting because:
- Some attendees may be health entrepreneurs interested in side income opportunities
- The organizer runs quarterly mixers in multiple cities — future cycles may have more relevant formats
- The venue (Retreat by TGS) is a known event space that may host other wellness events
