# Business Credit Scout — Aug 6, 2026 Session

## Leads Found: 4

| ID | Name | Email | HN User | Tags |
|----|------|-------|---------|------|
| 234903208 | Pavel Karoukin | pavel@karoukin.us | hippich | business_credit, startup, HN_user |
| 234903210 | Adam Zerner | adamzerner@protonmail.com | adamzerner | business_credit, startup, HN_user |
| 234903211 | Rytis Sileika | pub@pulegium.eu | rytis | business_credit, sysadmin, HN_user |
| 234903212 | Matt Kull | matt@revzilla.com | mkull | business_credit, ecommerce, HN_user |

## HN Queries Used

1. `business credit card` → 39 unique authors across Ask HN + stories
2. `small business loan` → merged with above
3. `startup funding` → merged with above
4. `business credit vs funding` → merged with above
5. `seeking investor startup` → 1 new author with email (labvie, excluded — no last name)

## Platform Test Results (All Blocked)

| Platform | Method | Result |
|----------|--------|--------|
| Reddit JSON API | curl | "Blocked due to network policy" (code 019fd5f0-2d89) |
| Reddit old.reddit.com | curl | Redirect to login |
| Reddit old.reddit.com | browser_navigate | Redirect to login |
| Google Search | curl | reCAPTCHA (6LfwuyUTAAAAAOAmoS0fdqijC2PbbdH4kjq62Y1b) |
| Twitter/X search | browser_navigate | Login wall (/i/jf/onboarding/web) |
| LinkedIn profile | browser_navigate | Authwall redirect |
| ProductHunt search | browser_navigate | Cloudflare "Performing security verification" |
| IndieHackers interviews | browser_navigate | Empty page (Ember JS app) |
| IndieHackers interviews | curl | Ember bootstrap, no content |
| SCORE.org | browser_navigate | Cloudflare "Performing security verification" |
| DuckDuckGo Lite | curl | Timeout (exit 28) on all queries |
| Bing Search | curl | 119KB HTML, results in JS components |
| Meetup.com | curl | 250KB HTML, group names only, no emails |
| YouTube business channels | curl | 8 channels tested, 0 emails on About pages |
| Business coach directories | curl | businesscoach.com, noobpreneur.com — no emails |
| Craigslist resumes | curl | JS overlay blocks individual listing details |
| Techstars portfolio | curl | 235KB React app, founder count in JSON, no emails |
| YC companies | curl | 28KB HTML, JS-rendered |
| NAV.com | curl | 576KB HTML, only press@nav.com |
| Fundera contact | curl | 37KB HTML, only support@fundera.com |

## Working Source

**Only Hacker News API (Algolia)** — returned usable data for all queries. Firebase API for user profiles. GitHub API for name verification.

## Time Breakdown

- Platform testing: ~25 min (15 platforms)
- HN search + profile checks: ~20 min (50 profiles, 5 queries)
- GitHub cross-reference: ~5 min (4 users)
- DB inserts + verification: ~5 min
- Total: ~60 min
