# Fresno Metro Source Reliability

## Discovery Attempts — Aug 10, 2026

This session tested every major free lead source for Fresno metro. Results: **0 new leads from supplementary sources**.

### Church Staff Directories
- **Status:** Connection timeouts
- **URLs tried:** fresnofirstbaptist.org/staff, fresnofb.org/staff, calvaryfresno.com/staff
- **Result:** HTTP 000 (connection failed)
- **Conclusion:** Unreliable for automated cron

### Obituary Sources
- **Legacy.com / Fresno Bee:** JS-rendered listing page, no survivor names extractable
- **Frazer CMS sitemaps:** Not confirmed for Fresno metro funeral homes
- **Pioneer Press:** MN-only, not applicable
- **Conclusion:** Obituaries not viable for Fresno prospecting

### Craigslist
- **Status:** HTTP 429 blocked
- **Result:** "Your request has been blocked" (BlockID 39468)
- **Conclusion:** Hard blocked, do not retry

### WhoDoYou Directory
- **Status:** 403 Access Denied
- **URL tried:** whodoyou.com/l/fresno-ca/nutritionist
- **Result:** 111 bytes "Access Denied"
- **Conclusion:** Bot protection blocks automated access

### SearXNG
- **Status:** Empty results for city-specific queries
- **Instance:** http://100.118.196.66:8888
- **Queries tried:** "Fresno church staff directory", "Fresno gym owner personal trainer"
- **Result:** Empty or non-local results (Czech sites, YouTube, TikTok)
- **Conclusion:** Unreliable for targeted local discovery

### Meetup.com
- **Status:** Event data only, no contact info
- **Result:** Found wellness events but no organizer/attendee contact details
- **Conclusion:** Useful for event intelligence, not lead extraction

### Bing RSS
- **Status:** Generic results only
- **Query:** "Fresno wellness coach email"
- **Result:** Wikipedia, generic links
- **Conclusion:** Not useful for local contact extraction

### Fresno Chamber of Commerce
- **Status:** 404 on directory page (Aug 10)
- **Update Aug 14:** fresnochamber.com and fresnochamber.com/directory/ both load (94KB HTML) but directory data is JS-rendered — no business listings in static HTML. Only generic nav elements ("Search", "Community Profile", "Join Our eNews List") extractable.
- **Conclusion:** Directory page unavailable for automated extraction

### SearXNG (Updated Aug 14, 2026)
- **Status:** 15/15 queries returned results (no timeouts)
- **Queries:** "Fresno wellness coach", "Fresno network marketing", "Fresno health coach", "Fresno MLM consultant", "Fresno nutritionist", "Fresno fitness coach", "Clovis wellness", "Visalia health coach", "Fresno essential oils distributor", "Fresno Beachbody coach", "Fresno Arbonne consultant", "Fresno Herbalife", "Fresno yoga studio owner", "Fresno gym owner", "Fresno personal trainer"
- **Result:** 55 URLs collected but ALL were generic/non-local — City of Fresno, TripAdvisor, Visit California, Wikipedia, Czech sites (kudyznudy.cz, slevomat.cz), Yelp generic listings, MLM company homepages (not local consultants)
- **Conclusion:** Returns results but zero actionable local contact data. Do not waste extraction cycles on SearXNG output for Fresno.

### Web Discovery via Direct Site Visits (Aug 14, 2026)
- **Approach:** Visit promising SearXNG URLs directly with curl, extract emails + names from HTML
- **Result:** 12 sites visited, 1 viable lead found (Jesse Pichardo, fresnofitnesstrainer.com)
- **Duplicate:** Jesse Pichardo was already in pipeline (ID 235030994) — 0 new inserts
- **Finding:** Direct site visits CAN yield real leads but duplicates are likely; dedup check is essential
- **Chamber sites:** JS-rendered, no static data
- **MLM directories:** mlmdiary.com returned 429/blocked; herbalnutrition.com returned empty
- **Yoga studio team pages:** toweryogafresno.com returned 0 bytes
- **Sofia Health coach directory:** No coach data in static HTML (JS-rendered)

### Legacy.com Fresno Bee Sitemap (Aug 14, 2026)
- **URL:** `https://www.legacy.com/obituaries/fresnobee/obituary-sitemap.xml`
- **Size:** 1.68MB, 10,000 entries
- **Format:** `<loc>` + `<lastmod>` ONLY — NO `<news:title>` or `<news:publication_date>` tags
- **Date range:** 2022-06-27 to 2026-08-13
- **Usefulness:** Low for prospecting — obituary names only, no contact info. Requires individual page fetches for survivor extraction.
- **Note:** Same format as Tennessean sitemap (see `references/legacy-guestbook-api.md` for newspaper sitemap parsing)

## Working Sources for Fresno Metro

| Source | Status | Yield | Notes |
|--------|--------|-------|-------|
| NPI Registry API | ✅ Working | 2,111 providers (6 cities × 15 taxonomies) | Only reliable free source |
| Existing pipeline enrichment | ✅ Available | 12,000 records in oliabo_atlanta | Mature pool, needs email/phone enrichment |
| Bing RSS | ⚠️ Limited | Generic only | Not useful for contacts |

## Recommended Strategy

For Fresno metro, **do not waste cycles on supplementary discovery**. Instead:

1. **Enrich existing leads** — 12,000 records in pipeline, most lack emails
2. **Phone outreach** — 4,776+ leads have phone numbers (verified in ecosystem_central)
3. **Cross-reference enrichment** — Use existing name+city data to find emails via targeted searches

## When Pipeline Is Mature

If NPI discovery returns providers but deduplication skips 100% of them, the pipeline is mature. See `pipeline-maturity-signals.md` for the exact checklist.
