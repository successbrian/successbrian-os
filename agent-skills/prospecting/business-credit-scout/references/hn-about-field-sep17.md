# HN About-Field Email Extraction — Sep 17 Results

> Sep 17 cron session confirmation. Supersedes generic "HN comment search" notes.

## Session Results

| Metric | Value |
|--------|-------|
| HN profiles checked | 111 |
| Fresh emails found | 4 |
| Inserted to DB | 4 |
| HN Algolia comment phrases tried | 12+ (0 results) |
| HN Algolia business-credit queries tried | 10+ (0 results) |

## Profiles Found (Sep 17)
- Jordigh Octave <jordigh@octave.org> (HN:jordigh, karma=19187)
- Alan Hollis <me@alanhollis.com> (HN:Alan01252)
- Jamey Stonemaier <jamey@stonemaier.com> (HN:savanaly, Stonemaier Games)
- Victor Roikoi <victor@roikoi.com> (HN:victortrac)

## HN About-Field as Primary Source

When Reddit (403), Twitter (401), and HN Algolia comment-phrase search are all saturated/blocked:

1. Use HN Algolia `tags=story` to find Show HN story authors (founders showcasing products)
2. Check each author's HN Firebase about field: `https://hacker-news.firebaseio.com/v0/user/{username}.json`
3. Extract emails with regex `[\w.+-]+@[\w.-]+\.[\w]{2,}` on the `about` field
4. Decode HTML entities first (`html.unescape()`)
5. Filter: skip noreply, support@, admin@, info@, hello@, my_, your@, example.com, gmai.com, placeholder emails
6. Parse name from email local part: `first.last@domain` → Firstname Lastname

## HN Comment Search — Name Parsing Warning

HN comment text name extraction produces mostly garbled results:
- Company names as first names (e.g., "Developers Earthwallet", "Hiring Mycompany")
- Handles as names (e.g., "Samuraiforhire Gmail", "Quasi Entrepreneur")
- Role-based emails (e.g., "Ryan Mobilecto", "Rob Fundingcircle")

**Recommendation**: Prioritize HN about-field extraction. Use comment search as secondary source.

## Success Rate Comparison
- HN about-field: ~5-6 fresh emails per 20-111 profiles checked (2-5% hit rate)
- HN comment search: higher raw email count but ~60% have unusable name parsing
- Reddit: IP-blocked (403) since Sep 2026
- Twitter v2: 401 without bearer token since Sep 2026
- HN Algolia comment phrases: saturated since Sep 8, 2026
