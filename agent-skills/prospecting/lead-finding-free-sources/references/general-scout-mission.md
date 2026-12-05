# General Scout — Mission & Source Catalog

The General Scout (`general-scout`) owns all miscellaneous lead sources not covered by specialized agents (Dead-MLM → Sipology; Gundry-Followers → Dr. Gundry's audience; city scouts → regional lead inventory).

## Source Rotation

Each cycle picks ONE source and scrapes it. Rotate through all 9 sources. If a source returns 0 real leads after 3 attempts, deprioritize it.

## Source Catalog

### 1. Local News — Promotions, Hires, Awards
SearXNG queries:
- `site:[localnews.com] "promoted" OR "appointed" OR "joined" [city]`
- `site:[localnews.com] "new hire" [city]`
- `site:[localnews.com] "award" OR "honored" OR "recognized" [city]`

Target sites: bizjournals.com, patch.com, startribune.com, local chamber blogs

**What works:** People with "contact me" in their public posts, award winners with bios

### 2. Eventbrite Event Organizers
Grab event listings then curl individual event pages for organizer names.
- Listing: `curl https://www.eventbrite.com/d/mn--[city]/events/`
- Per-page: grep for JSON-LD organizer patterns

### 3. Craigslist Deep Scrape
Open individual resume/gig listings and extract contact info.
- Search: `https://[city].craigslist.org/search/res` (resumes)
- Per-posting: look for `<section id="postingbody">` for names, emails, reply info

### 4. Business License Filings
SearXNG: `site:sos.state.[state].us "business" "[city]"` or `"business license" "[city]" "[state]"`

### 5. Podcast Guest Lists
SearXNG: `"podcast" "interview" "[city]" "wellness"`, `"featured on" "podcast" "[city]"`

### 6. "40 Under 40" / "Best of" Lists
SearXNG: `"40 under 40" "[city]" [year]`, `"30 under 30" "[city]"`, `"Top [profession]" "[city]"`

### 7. Church Staff Directories
SearXNG: `site:*.org staff directory [city]`, `site:*.church staff [city]`

### 8. School Staff Directories
SearXNG: `site:[schooldomain].org staff`, `/faculty` in target cities

### 9. Obituaries (Surviving Family)
Funeral home websites (simple HTML) are best. Legacy.com is JS-rendered.

## Storage — people_unified (UPDATED June 13, 2026)

All leads go to `people_unified.people.people`:

```sql
INSERT INTO people.people (id, first_name, last_name, source, tags, status) 
VALUES (nextval('people.people_id_seq'), 'First', 'Last', 'general-scout', ARRAY['tag'], 'new');

INSERT INTO people.emails (person_id, email, source) VALUES (ID, 'email', 'general-scout') ON CONFLICT DO NOTHING;
```

**CRITICAL (June 27, 2026):** The `id` column has no DEFAULT — must use `nextval('people.people_id_seq')`.

## Primary Working Source — Podcast RSS Host Emails (verified Aug 24, 2026)

The single most reliable turnkey method: iTunes Search API → podcast RSS → **host-only**
email from `<itunes:owner>`/`<managingEditor>`/`<webMaster>`. Keyless, no rate limit,
~15% of feeds pass the full name+email filter. Writes `source='general-scout:podcast-rss'`,
`source_url=feedUrl`, `city='podcast'`.

Script: `~/.hermes/profiles/altair/scripts/general_scout_podcast_scrape.py` (edit `TERMS`
to rotate niches; dedupes by email against `lead_scraper.oliabo_leads`).

**Niche rotation note (Aug 24):** wellness/MLM/direct-sales/content-creators are saturated
(2,464 rows). Rotated to business/finance/trading/real-estate/fitness/coaching → +45 new in
one cycle. BUT these niches surface many **brand-named** podcasts (artistName = "Tailor
Brands", "Rental Property", "Morgan Stanley", "Impact Theory", "Yoga Journal"), so the
`BAD_NAME` blacklist must include business words (brands, expert, property, rental, sales,
training, bitcoin, crypto, financial, wealth, etc.) and `GEN` must reject role emails
(`help@`, `reachus@`, `ourideas@`, `partnerships@`, `producer@`, `clientservices@`,
`social@`, `podcat@`). Also watch **name/email mismatch**: when the email local-part clearly
belongs to a producer/editor (e.g. `wil@...`, `ctucker@...` for a host named "Natalie
Palmer"/"Megan Smith"), the feed's owner tag is a third party — drop it (SKIP_EMAILS).

## High-Yield Patterns (June 27, 2026)

1. **LinkedIn posts** with `"reach me at"` - users explicitly share emails
2. **Industry press releases** - publish contact emails in boilerplate
3. **Franchise announcements** - business owners named in grand opening stories
4. **SCORE mentor profiles** - business volunteers with professional backgrounds
5. **Professional directories** - coaches, consultants with public profiles

See `references/general-scout-sources-session.md` for working examples from this session.