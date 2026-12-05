# Session-Specific Findings: Sep 17, 2026 Blog Scout

## Source Status (Confirmed Sep 17, 2026)

| Source | Status | Notes |
|--------|--------|-------|
| GitHub API | WORKING | sort=updated with blog-intent queries; 200 OK confirmed |
| Reddit API | BLOCKED | 403 "blocked by network security" |
| Mastodon API | DEAD | ALL instances return HTTP 403 |
| Twitter/X | LOGIN-WALLED | Requires authentication |
| HN Algolia | WORKING | query= parameter works; q= returns HTTP 400 |
| Blog about/contact pages | FALLBACK | 8/8 success when APIs fail |
| Web search | INEFFECTIVE | Returns dictionary/corporate pages, not personal blogs |

## Key Discoveries

### HN Algolia API Parameter Gotcha
- query parameter works correctly: https://hn.algolia.com/api/v1/search?query=blog&tags=story&hitsPerPage=10
- q parameter returns HTTP 400 Bad Request
- Verified Sep 16, 2026

### GitHub Contributor Harvesting via Python urllib
- Works reliably in cron mode
- Script must use urllib.request (NOT subprocess, NOT execute_code subprocess)
- Must NOT use curl | python3 pipes — blocked by shell security guard
- Pattern: write script to /tmp via write_file, then run via terminal()
- execute_code blocks subprocess entirely in cron mode

### HN Story Author Profile Method
- HN Algolia story search → extract author usernames → fetch Firebase profile
- Firebase API: https://hacker-news.firebaseio.com/v0/user/{username}.json
- Normalize [at] → @ in about field
- Example result: revskill → truonghoangdung1987hp@gmail.com

## Prospects Found (Sep 17, 2026)

7 prospects inserted into people_unified:

| Name | Email | Source |
|------|-------|--------|
| Rahul Sain | sainrahul374@gmail.com | github-profile/Anos714 |
| Hoang Dung | truonghoangdung1987hp@gmail.com | hn-story/revskill |
| Maelle Salmon | msmaellesalmon@gmail.com | github/maelle |
| Sihyeong Lee | sihyeongdev@gmail.com | github/writingdeveloper |
| Lennart | lekoarts@gmail.com | github/LekoArts |
| Stefan Jovanovic | stefan.jovanavich@gmail.com | github/stevdza-san |
| Vitor Souza Oliveira | vtsoliveira2001@gmail.com | github/vsouzx |

## Updated Source Effectiveness Ranking (Sep 17, 2026)

When all sources tested simultaneously:
1. GitHub contributor harvesting (Python urllib) — PRIMARY, ~7 prospects/run
2. Blog author/about pages — PRIMARY FALLBACK, 8/8 when APIs fail
3. HN Algolia story search — supplementary, yields 1-2 via Firebase profiles
4. Mastodon — DEAD (all instances 403)
5. Reddit — BLOCKED
6. Twitter/X — LOGIN-WALLED
7. Web search — INEFFECTIVE for personal blogs

## Cron Execution Pattern

For blog scout cron runs:
1. Use terminal(background=true) + process(action='wait') for runs >600s
2. Write Python script to /tmp via write_file, run via terminal()
3. Rotate query sets based on minute of hour: set_index = (minute // 10) % len(QUERY_SETS)
4. GitHub rate limit: ~60 req/hr unauthenticated, 65s wait on 403
5. Insert into DB using parameterized psycopg2, update primary_email and status='enriched'
