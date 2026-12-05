# GA Tax Sale Access Patterns

## DeKalb County GA — Sep 1 2026 Bid Day

### Direct Curl Results
- `dekalbcountyga.gov/property-appraisal/welcome` — 200 OK, but Drupal site requires JS navigation to reach tax sale content
- `dekalbcountyga.gov/tax-commissioner` — **404**
- `dekalbcountyga.gov/tax-commissioner/tax-sales` — **404**
- `dekalbcountyga.gov/node/347` — **404**
- `qpublic9.qpublic.net/ga_search_dw.php?county=ga_dekalb` — **Cloudflare error 1016**
- `georgiataxsales.com/county/dekalb/` — empty response

### Working Alternative
**PublicSurplus** (`publicsurplus.com`) is the primary access point for GA county tax sale listings and bidding. Registration is required before participation.

### Lessons
- GA county tax commissioner pages often 404 even when the tax sale is live — the county may use a subdomain or separate portal
- qpublic.net often returns Cloudflare challenges for GA counties; not reliable for automated extraction
- Do not assume county site structure from URL patterns — verify with a live request before building automation

## General GA Tax Sale Notes
- GA is non-judicial for tax foreclosures (fast 32-day timeline, NO redemption period)
- Tax Commissioner office runs the sale, not the court
- Registration typically requires: entity info, banking reference, sometimes a bidder deposit
- Listings often include: parcel ID, owner, assessed value, tax due, minimum bid
