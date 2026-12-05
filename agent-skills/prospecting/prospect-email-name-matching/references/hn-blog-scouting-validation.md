# HN Blog Scouting — Email Validation & Name Extraction

## Context
Session: 2026-08-28 — Blog scout task. Source: Hacker News (HN). Goal: Find 5-10 prospects with names + emails for `people.people` table (source='blog-scout').

## Sources Attempted
| Source | Result | Notes |
|--------|--------|-------|
| Reddit (/r/Blogging JSON) | BLOCKED | HTTP 403/451 |
| Reddit (old.reddit.com) | BLOCKED | HTTP 403 |
| Twitter/X | BLOCKED | API rate-limited |
| SearXNG (Hermes backend) | POISONED | All queries return Cambridge/Merriam-Webster dictionary results |
| Bing HTML | FAILED | 0 result links |
| Dev.to API | LIMITED | Authors returned but `users/by_username` endpoint 404 |
| GitHub user search | FAILED | 100 users with 'blog' in bio, 0 with public email |
| Hashnode GraphQL | BLOCKED | Cloudflare 301 redirect |

## Successful Source: Hacker News

### Ask HN Posts Mined
| Post ID | Title | Comments | Prospects Found |
|---------|-------|----------|-----------------|
| 36575081 | 'Could you share your personal blog here?' | 1,810 | 7 |
| 38892150 | 'Experience Starting a Blog' | 58 | 0 |
| 14900376 | 'Starting blogging when you're not an expert' | 120 | 1 |
| 13966190 | 'Has attracting a blog audience become harder' | 81 | 0 |
| 42685534 | 'Is maintaining a personal blog still worth it' | — | 1 |
| 20894117 | 'How do you track your blog traffic' | — | 0 |
| 29732449 | 'Where to Blog' | — | 0 |
| 47625952 | 'I built a frontpage for personal blogs' | — | 0 |

### HN API Endpoints
- Algolia Search: `https://hn.algolia.com/api/v1/search?query=&tags=comment&numericFilters=story_id={ID}&hitsPerPage=50&page={N}`
  - Pagination cap: ~1,000 results (20 pages x 50). Pages beyond return 0 hits.
- Firebase Item API: `https://hacker-news.firebaseio.com/v0/item/{ID}.json`
  - No pagination limit, but rate-limited ~80 req/min.
- Firebase User API: `https://hacker-news.firebaseio.com/v0/user/{username}.json`
  - Returns `{id, karma, created, about, submitted[]}`.
  - `about` field is HTML-encoded (`&#x2F;`, `&amp;`, `<a href="...">`).

### Blog URL Extraction from HN Comments
HN comments contain blog URLs in two forms:
1. `<a href="https://...">link text</a>` — extract `href` attribute, decode HTML entities
2. Bare URLs: `https://example.com` — extract with regex `https?://[^\s<>\"'')\\]]+`

Filter out non-blog domains:
```python
SKIP_DOMAINS = ['twitter.com', 'x.com', 'github.com', 'google.com', 'w3.org',
                'wikipedia', 'amazon', 'keybase', 'linkedin', 'hachyderm',
                'bluesky', 'bsky', 'reddit.com', 'youtube.com', 'youtu.be',
                'instagram.com', 'hacker-news', 'hn.']
```

### Website Email Extraction
For each blog homepage, fetch and search for emails in:
1. Page HTML (footer/about sections)
2. /contact page
3. /about page
4. `<script type="application/ld+json">` JSON-LD author.name field

### False Positive Examples (from this session)
1. **wght@100..900** — matched regex but is CSS font-weight value from fasterthanli.me
2. **weblog@aaronsw.com** — email found on kramkarthik.com's contact page, but the link points to Aaron Swartz's site (aaronsw.com). Email belongs to Aaron Swartz, NOT Ram Karthik. Must verify email domain matches the blogger's own website.
3. **comments@paulstamatiou.com** — valid email for blog comments. Acceptable for contact scouting but lower priority.
4. **kontakt@marginalia.nu** — "kontakt" is German for "contact", generic form email, not personal.
5. **rcarmo@mastodon.social** — Mastodon username@instance.social, not a personal email.
6. **drew@social.freebitcoin.gay** — matched regex but is a Mastodon-style social email, not personal blog email. Real email drew@ddevault.org found on same page.

## Rate Limiting Notes
- HN Firebase API: ~80 req/min. Use time.sleep(0.2) between sequential fetches, or max_workers=15 with ThreadPoolExecutor.
- Algolia HN Search API: ~10 req/min for search. Pagination caps at 1000 results.
- GitHub API: 60 req/hour unauthenticated, 10 search req/min.

## Verified Prospects (11 total)
| Name | Email | Source |
|------|-------|--------|
| Dan Blows | d@nblo.ws | HN profile (id=275164447) |
| James Stanley | james@incoherency.co.uk | HN profile (id=275164448) |
| Joseph Szymborski | jszym@cosocial.ca | HN profile (id=275164449) |
| Karan Bhangui | karan.bhangui@gmail.com | HN profile (id=275164450) |
| Amir Rachum | amir@rachum.com | Blog website (id=275165332) |
| Kicks Condor | kicks@kickscondor.com | Blog website (id=275165333) |
| Drew DeVault | drew@ddevault.org | Blog website (id=275165334) |
| Steve Morin | steve@stevemorin.com | HN profile (id=275165335) |
| Paul Stamatiou | comments@paulstamatiou.com | Blog website (id=275166906) |
| Phil Eaton | phil@eatonphil.com | Blog website (id=275166907) |
| Alin Panaitiu | alin@panaitiu.com | HN profile (id=275167094) |
