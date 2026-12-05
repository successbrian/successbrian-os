# Event Verification — Blocked & JS-Heavy Sites

Techniques for verifying Atlanta wellness events when the source site is behind Cloudflare, is a JS-heavy SPA, or is otherwise uncooperative from cron context.

## 1. Cloudflare-Blocked Sites (e.g. scwfit.com)

**Problem:** Sites behind Cloudflare return "Attention Required!" / "You have been blocked" to curl or browser requests from cron.

**Workaround:** Don't fight Cloudflare. Use secondary confirmations:

### A. Search Engine Snippets
Google/Bing index the page content even when Cloudflare blocks direct access. Search:
```
site:scwfit.com "Atlanta MANIA" 2026
```
The snippet text in search results includes the event description with dates and venue. Examples:
> "July 31 – August 2, 2026. Grand Hyatt Atlanta Buckhead. Join hundreds of fitness professionals for 200+ dynamic sessions..."

### B. Aggregator Cross-Reference
Event aggregators independently index convention data:
- **10times.com**: Search `10times.com "SCW Atlanta MANIA"` — returns structured event data with dates, venue URL, organizer
- **cantonfair.net**: Also indexes conventions with dates
- **festivalnet.com**: Consumer-facing event calendar

### C. Confidence Heuristic
| Sources | Confidence |
|---------|-----------|
| Search snippet ONLY | Medium |
| Search snippet + 1 aggregator | High |
| Search snippet + 2+ aggregators | Confirmed |

## 2. Luma Events (JS-Heavy SPA, e.g. luma.com)

**Problem:** Luma events are React SPAs. Browser loads from cron time out after 60s (no JS worker to hydrate). Browser is not usable.

**Workaround:** Extract embedded JSON-LD from the raw HTML using curl:

```bash
curl -sL --max-time 10 'https://luma.com/<event-id>' | \
  grep -oP '<script type="application/ld\+json">\K.*?(?=</script>)'
```

The JSON-LD is injected server-side in the `<head>` and contains:

```json
{
  "@type": "Event",
  "name": "EVENT NAME",
  "startDate": "2025-11-23T15:00:00.000-05:00",
  "endDate": "2025-11-23T20:00:00.000-05:00",
  "eventStatus": "https://schema.org/EventScheduled",
  "location": {
    "@type": "Place",
    "name": "Venue Name",
    "address": {
      "streetAddress": "123 Main St",
      "addressLocality": "Conyers",
      "addressRegion": "Georgia"
    }
  },
  "description": "Full event description text...",
  "offers": [{
    "@type": "Offer",
    "name": "General Admission",
    "price": 0,
    "priceCurrency": "usd",
    "availability": "https://schema.org/InStock"
  }]
}
```

**Key fields to check:**
- `startDate` — past or future?
- `eventStatus` — should be `EventScheduled` for active events
- `location.address` — city, state for territory matching
- `offers[].price` — free events (`"price": 0`) are well-attended
- `organizer` — array of organizer names/URLs for future monitoring

**Real-world example (Jul 5, 2026):**
- Event: "ATLANTA WELLNESS SUMMIT & NETWORKING EVENT"
- URL: `luma.com/64m8f7ub`
- `startDate`: 2025-11-23 — **past**
- Location: Platinum Wellness Spa, Conyers GA
- Organizer: Angelica / Wellnex02
- Price: Free (General Admission, $0)
- Conclusion: Past event, but organizer Wellnex02 is a recurring host worth monitoring

## 3. Luma's Apple App Store Link Detection

Luma pages include an `apple-itunes-app` meta tag in the head:
```html
<meta name="apple-itunes-app" content="app-id=1546150895, app-argument=luma://event/evt-K5i1orfsLXn0vdU">
```
The `app-argument` contains a `luma://` deep link with the internal event ID (`evt-K5i1orfsLXn0vdU`). The luma.com short ID (`64m8f7ub`) maps to this internal ID. Not actionable from cron but useful for knowing the event ID schema.

## 4. When to Bypass Browser Entirely

For event verification, the browser tool is overkill. Prioritize in this order:

1. **Search engine** — fastest, works against Cloudflare-blocked sites
2. **Aggregators** (10times, cantonfair, festivalnet) — structured data
3. **curl + JSON-LD extraction** (Luma) — gets canonical data without JS
4. **Browser** — only for events where none of the above work and JS rendering is essential
