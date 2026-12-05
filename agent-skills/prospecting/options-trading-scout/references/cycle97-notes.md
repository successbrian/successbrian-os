# Cycle 97 Notes — Aug 27, 2026 (YouTube video-description sweep)

## Result
- **9 clean net-new** (DB people 2119 → 2128, IDs 271039312–271039320)
  All 9 verified: primary_email set + emails row + tags @> ['options_trading'] (9/9/9).

## Method
### YouTube Prospecting — Video Description Sweep (PRIMARY)
- Pivoted from channel-search to **video-search** with `type=video` parameter
- Then fetched full video descriptions via `videos.list` (much richer than channel About)
- 10 search queries: "options trading strategies", "covered call writing", "wheel strategy explained", "theta gang strategy", "selling options premium", "monthly income options", "options trading for beginners", "wheel strategy tutorial", "covered call income", "cash secured put strategy"
- Found **22 unique email prospects** in video descriptions
- Then scraped linked personal websites for additional emails + meta-tag author names

### Brand vs Person Filtering (CRITICAL)
- 13 of 22 raw hits were BRAND/CHANNEL names, not persons:
  - "The Plain Bagel" (finance news brand)
  - "Social Proof" (ads/brand channel)
  - "Black Girl Stocks" (community/brand)
  - "Stock Dads" (brand)
  - "Kelvin Learns Investing" (single-name handle, not real person)
  - "Financial GK" (brand)
  - "BWB Consulting99" (brand)
  - "Kamikaze Cash" (single-name handle)
  - "Trade With Me" (generic handle)
  - "The Smart Option Seller" (Lee Lowell — already in DB from cycle 88)
  - "Income Options Trading" (brand channel)
  - "Lenidy" (single-name handle)
  - "Lenidy" — also had lenidyofficial@gmail.com + api-services-support@amazon.com
- Kept only 9 with **clearly identifiable person names** (first + last, both capitalized, real-looking)

### Personal Website Scraping
- marktilbury.com, landerschlessinger.com, creatorsagency.co yielded cleanest emails
- Meta tag `<meta name="author">` + `<meta property="og:author">` + JSON-LD Person schema
- Sentry/wixpress/2x.png emails = Wix/Next.js internal — BLOCKED

## Clean net-new (9)
| ID | Name | Email | Source Query |
|----|------|-------|--------------|
| 271039312 | Brad Finn | TheFinnMindset@gmail.com | options trading strategies |
| 271039313 | Andrei Jikh | andrei@majikh.com | selling options premium |
| 271039314 | Rahul Jain | collabs.rahuljain@gmail.com | monthly income options |
| 271039315 | Karson Gaule | karsongbusiness@gmail.com | monthly income options |
| 271039316 | Mark Tilbury | mark@marktilbury.com | monthly income options |
| 271039317 | Chris Sain | chrissainjr@gmail.com | monthly income options |
| 271039318 | Ryan Scribner | ryanscribner@creatorsagency.co | options trading for beginners |
| 271039319 | Dontez Akram | dontezakram@gmail.com | options trading for beginners |
| 271039320 | Lander Schlessinger | business@landerschlessinger.com | options trading for beginners |

## Key findings / pitfalls
- **Video description sweep >> Channel About sweep** — video descriptions have 10x more contact info (creator email for sponsorships, business inquiries, collabs)
- **Brand-name filtering is essential** — ~60% of YouTube "options" channels are brands/communities, not individual traders. Filter by: first+last name both capitalized, OR a personal-domain email (not @gmail/@youtube)
- **Wix/Next.js sentry.wixpress.com emails = noise** — every Wix site has dozens of these hashed internal emails
- **Personal website meta tags** (`<meta name="author">`, `<meta property="og:author">`, JSON-LD `"@type":"Person"`) give the most reliable real-name confirmation
- **creatorsagency.co** is a creator management agency — Ryan Scribner's email is a real lead, not spam
- **api-services-support@amazon.com** = AWS internal, NOT a real prospect
- **Sentry ingest URLs** (e.g., `@o4508954026115072.ingest.us.sentry.io`) = error tracking, not a person
- **icecoffeehourpartnerships@gmail.com** = podcast partnership, not options trader

## Next cycle
- Re-mine vol-surface / implied-vol GitHub frontier (cycle 96 goldmine: `implied volatility surface` p4+, `svi calibration` p3+, `vega greeks options` p5+)
- YouTube: rotate search terms — `monthly options income`, `option selling tutorial`, `premium selling strategy`, `naked put selling`, `iron condor income`
- YouTube: try `type=channel` again with broader queries to find NEW creators not yet swept
- Drain remaining reserves from previous cycles before fresh search
- awesome-quant / awesome-systematic-trading re-sweep (accrue contributors)
