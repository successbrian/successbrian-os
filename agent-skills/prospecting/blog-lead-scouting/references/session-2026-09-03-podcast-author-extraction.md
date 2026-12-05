# Session 2026-09-03 — Podcast Author Name Extraction Refinement

## Problem Encountered
When extracting podcaster information from Apple Podcasts RSS feeds, the `<itunes:author>` field sometimes contains a show/network name rather than the actual person's name. This can lead to inserting show names as person names in the database, which violates the "real person" requirement for prospects.

## Examples from Session
1. **Blogging Shodkk Podcast**
   - `<itunes:author>Blogging Shodkk</itunes:author>`
   - `<description>I am Shantanu from blogging.shodkk.com here I am going to share my journey of blogging...</description>`
   - Actual person: Shantanu (first name only, last name unknown)

2. **Indian Mom Vlogs Latha Podcast**
   - `<itunes:author>Indian mom vlogs Latha</itunes:author>`
   - `<description>I was kind of pushed into blogging, and it has transformed my life...</description>`
   - Actual person: Latha (first name only, last name unknown)

3. **Boss Lady Bloggers Podcast**
   - `<itunes:author>Genasys Asbury</itunes:author>`
   - This one correctly contained the person's name

## Solution Implemented
When the `<itunes:author>` field appears to contain a show/network name (indicators: multiple words, descriptive phrasing, brand-like terms), check the `<description>` or `<itunes:summary>` fields for the actual person's name.

Extraction heuristic:
1. First try to extract name from `<itunes:owner>` → `<itunes:name>` and `<itunes:email>`
2. If that fails or shows a show name, check `<itunes:author>`
3. If `<itunes:author>` looks like a show name, parse `<description>` or `<itunes:summary>` for person name patterns
4. Apply standard validation: reject obvious non-names, validate email format

## Specific Cases Handled Today
- For "Blogging Shodkk": Extracted "Shantanu" from description with email `podcasts49+12bea9d0@anchor.fm`
- For "Indian mom vlogs Latha": Extracted "Latha" from description with email `podcasts8+73f32dc@anchor.fm`
- For "Boss Lady Bloggers": Used author "Genasys Asbury" directly with email `hello@bossladybloggers.com`

## Database Insertion Results
Successfully inserted 5 prospects:
1. Genasys Asbury - hello@bossladybloggers.com (ID: 288431552)
2. Chandra Shekhar Chattopadhyay - podcasts43+1fa006d0@anchor.fm (ID: 288432768)
3. Shantanu - podcasts49+12bea9d0@anchor.fm (ID: 288435459) [last name empty]
4. Latha - podcasts8+73f32dc@anchor.fm (ID: 288439616) [last name empty]
5. Darren Rowse - drowse@mac.com (ID: 271236582) [existing record, email already present]

## Validation Notes
- Empty last names are acceptable when only a first name can be reliably extracted
- Anchor.fm email patterns (podcasts+\*+@anchor.fm) are valid for podcast-hosted shows
- The insertion process properly handled duplicates via ON CONFLICT DO NOTHING