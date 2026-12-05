# Psychology Today Discovery — Post-NPI Saturation Source

## ⚠️ Update (Aug 25, 2026) — Psychology Today Is BLOCKED

**Both directory listing pages AND individual profile pages return HTTP 403 Forbidden** when accessed via curl in cron mode. This contradicts the Aug 24 assessment that "curl with Mozilla User-Agent returns full HTML" with no bot protection. The bot protection has since been tightened (or was already active and the Aug 24 test was anomalous).

### Reproduction (Aug 25, 2026):
```
curl -sL --compressed -A "Mozilla/5.0 ..." "https://www.psychologytoday.com/us/therapists/ca/fresno?page=0"
-> HTTP 403 Forbidden (nginx/1.26.3)

curl -sL --compressed -A "Mozilla/5.0 ..." "https://www.psychologytoday.com/us/therapists/whyell-family-therapy-coarsegold-ca/956208"
-> HTTP 403 Forbidden
```

**Do NOT attempt Psychology Today in cron mode.** Pivot to Healthgrades instead (see `references/healthgrades-profile-crawling-aug25-2026.md`).

## Discovery Context (Aug 24, 2026)

When the NPI Registry API reached 100% saturation (v6 cycle: 0 new from 5,341 fetched), Psychology Today's therapist directory emerged as the primary alternative source for health/wellness professionals in Fresno metro.

## Source Profile

| Attribute | Value |
|-------|-------|
| URL pattern | https://www.psychologytoday.com/us/therapists/ca/[city]?page=N |
| Total Fresno therapists | 999 (server-rendered in dataLayer JSON) |
| Page size | ~20 therapists per page (JSON-LD ItemListElement entries) |
| Server-side rendering | Yes -- full HTML with data in script tags |
| Bot protection | None -- curl with Mozilla User-Agent returns full HTML |
| Individual profiles | https://www.psychologytoday.com/us/therapists/[slug]-[city]-ca/[id] |

## Data Structure

### Listing Page
- **JSON-LD** (script type="application/ld+json"): SearchResultsPage with mainEntity -> ItemList -> itemListElement (20 entries per page). Each has name, url, sameAs.
- **React RSC Payload** (~662K chars in script[5]): self.__next_f.push(...) with escaped JSON. Contains phone numbers but in positional RSC format -- hard to parse with regex.
- **HTML elements**: Therapist names, phone numbers, listing cards.

### Individual Profile Page
- **JSON-LD**: Person object with name, telephone, address, jobTitle
- **H1 tag**: Therapist name + credentials
- **title tag**: "Name, Credentials - Therapist in City, State"
- **tel: links**: Phone numbers in href="tel:..."
- **meta description**: Bio text

## Extraction Technique
1. Fetch listing page with `curl -sL --compressed -A "Mozilla/5.0 ..."`
2. Extract profile URLs from JSON-LD: pattern `/us/therapists/[slug]-[city]-ca/[id]`
3. Crawl individual profile pages (0.3-0.5s delay)
4. Extract name from JSON-LD Person, H1, or title tag
5. Extract phone from tel: link, JSON-LD telephone, or text regex (559/209 area codes)
6. Extract email from mailto links (rare -- usually contact form only)
7. Strip credentials from names (LMFT, LCSW, PhD, PsyD, etc.)
8. Filter out accessibility@psychologytoday.com (site-wide email)

## Pitfalls

1. URL pattern has `/` not `-` between city and ID: `slug-fresno-ca/123456`
2. Name credentials must be stripped -- H1 contains "Name, LMFT, PhD"
3. accessibility@psychologytoday.com is site-wide -- filter it out
4. ON CONFLICT DO NOTHING fails if no unique constraint -- use WHERE NOT EXISTS
5. Transient PostgreSQL socket failures -- use TCP (-h 127.0.0.1) not socket
6. React RSC data is positional -- do NOT parse the 662K script blob; use JSON-LD + H1 + tel:

## Verified Results (Aug 24, 2026)
- 5 listing pages fetched, ~100 profile URLs extracted, 40 profiles crawled
- 31 leads with phone numbers found, 19 unique after dedup, 19 inserted (status='suspect')
- Emails all filtered (accessibility@ only) -- phone-only leads

## Database Insert Pattern
Use staging table + WHERE NOT EXISTS dedup. Phones go in people.phones, emails in people.emails (filtered for accessibility@). Person status='suspect', lead_score=55, source='nashville_search'.
