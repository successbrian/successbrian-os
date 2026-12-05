# GitHub API Status Notice — Sep 19, 2026

**GitHub API is DEAD for health scouting.**

- Confirmed Sep 19: HTTP 403 after 2 unauthenticated requests
- Unauthenticated rate limit: 60 req/hr (not 10 req/min as previously documented)
- Auth appears expired — needs GITHUB_TOKEN for recovery
- GitHub was the PRIMARY health lead source before this date

## Fallback Order (Sep 19+)
1. HN Algolia via Python urllib (NOT browser_navigate) — check profiles for emails, but expect 0% yield for health founders (empty profiles)
2. Website author/about page extraction via browser_navigate
3. DB cross-reference from oliabo-edina sources (most entries already health-scouted)
4. Escalate to Brian for manual research or Ask Gemini ecosystem collab

## Impact
Health-scout DB growth from GitHub harvesting: ~0 new leads since Sep 19.
Health-scout DB: 3,033 people / 2,694 emails (Sep 20, 2026).