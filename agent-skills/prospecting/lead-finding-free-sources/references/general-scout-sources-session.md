# General Scout Sources (June 27, 2026 Session)

Working patterns discovered while running general-scout cron job. The goal was to find entrepreneurs, network marketers, small business owners, coaches, and course creators with names + emails.

## Successful Sources This Session

### 1. LinkedIn Public Posts with Contact Info
**Success rate: HIGH for emails — users explicitly share contact details**

Search pattern: `"reach me at" OR "contact @" site:linkedin.com -job -hiring -resume`

What works:
- Users posting about business opportunities include real contact info
- Email addresses are explicit in the description text
- Business owners, job seekers, and opportunity-seekers share contact details

Found: William Willen (will.willen@wwlr.com) - Founder WWLR, language services

### 2. Industry Association Press Releases
**Success rate: HIGH — PR contact emails published**

Search pattern: `"Chlor-Vinyl Industry Alliance" contact` or `"Vinyl Institute" media contact`

What works:
- Industry associations publish media contact emails in press releases
- These are real business professionals
- Often found via bizjournals.com, industry news sites

Found: Gil Connolly (gconnolly@vinylinfo.org) - Vinyl Institute

### 3. Local Business News / Franchise Announcements
**Success rate: MEDIUM — names + context, but emails often not public**

Sources:
- bizjournals.com local business news
- Franchise announcement press releases
- Chamber of Commerce news sections

Found: Jay Astoske (Mr. Electric franchise), Melissa Clonts (JETSET Pilates), Lucy Warenski (Sticky Fingers Cooking), Marilyn Otto (LINE-X franchise)

### 4. Professional Directory Profiles
**Success rate: MEDIUM — LinkedIn and professional profiles show location/role**

Examples:
- SCORE mentor profiles (Becky Hamilton)
- Life coach faculty directories (Juliette Perlmutter)
- Business coach websites (Gemma Bonham-Carter)

### 5. Small Business Award Announcements
**Success rate: MEDIUM — named award winners with bios**

Search pattern: `"Small Business Award" winner contact 2024 2025`

Found: Amber Hart - Melbourne Small Business Innovation Award winner

## Database Insertion Pattern (Corrected)

For `people_unified` database, the `people.people` table requires explicit sequence usage:

```sql
-- Correct pattern (found during session):
INSERT INTO people.people (id, first_name, last_name, source, tags, status) 
VALUES (nextval('people.people_id_seq'), 'First', 'Last', 'general-scout', ARRAY['tag'], 'new');
```

The original pattern that failed:
```sql
-- This fails: null value in column "id" violates not-null constraint
INSERT INTO people.people (first_name, last_name, source, tags, status) 
VALUES ('First', 'Last', 'general-scout', ARRAY['tag'], 'new');
```

## Search Operator Tips

When using web_search:
- Use `site:domain.com` to focus on specific platforms
- Use `-job -hiring -resume` to filter out job-seeking results
- Search for `"contact" email` combined with business titles
- Include years (2024, 2025) for fresh content

## Quality Signals

High-value leads from this session showed these patterns:
1. Explicitly shared email in public post/page
2. Named business owner/franchise owner in announcement
3. Professional with verifiable business/role (SCORE, coaches)
4. Award recipients (self-selected influencer status)

## Next Steps

For leads without verified emails:
- Run maigret enrichment on names via social platform search
- Check ZoomInfo/RocketReach style lookups
- Use social media scraping to find public handles