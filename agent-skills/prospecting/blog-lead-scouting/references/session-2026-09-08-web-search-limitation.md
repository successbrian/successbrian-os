# Session 2026-09-08: Blog Scout Web Search Limitation Validation

## Context
Cron job executed blog-scout using `web_search` tool to query Reddit, blogging forums, Twitter for blogger prospects asking about starting/growing/monetizing blogs.

## Results
- **All web_search queries returned dictionary/wiki/corporate pages** — not actual forum posts or blogger contact pages
- Reddit blocks unauthenticated access (returns login page)
- Blogger directories (Bloglovin, AllTop) require login or don't expose emails publicly
- WordPress.org forums return 404
- Twitter searches return platform pages, not user tweets

## Existing DB State
- `blog-scout` source: **12,929 leads** in people_unified
- Many existing leads have verified emails (personal domains: gmail, yahoo, protonmail, hotmail, icloud, me.com, openteams.com)

## Confirmation
This validates the skill's existing **BLOCKED/DEPRECATED SOURCES** table:
| Source | Status | Notes |
|--------|--------|-------|
| Reddit API | **BLOCKED** | Returns 403 "blocked by network security" HTML page. Pushshift deprecated. |
| WordPress.org forums | **BROKEN** | Search URLs return 404. REST API endpoint unknown/unreliable. |
| Web search (general) | **INEFFECTIVE** | Returns dictionary/wiki/corporate pages, not forum discussions or personal blogs. |

## Recommendation
**Blog scout cron jobs MUST use GitHub-based workflow** (topic:personal-blog + blog-intent term search → clone depth=30-50 → git log %an|%ae) as documented in the skill's primary workflow.

The web_search approach should NOT be used for blog prospecting — it cannot penetrate forum/community content.

## Alternative Channels (per skill)
1. **Mastodon v2 API** — validated as primary source Sep 7 2026 (7 net-new in 88s, no GitHub)
2. **Podcast RSS (iTunes Search API → Anchor.fm RSS → itunes:owner email)** — high contactability but slow (300s cron timeout)
3. **Hacker News** — supplementary for technical bloggers
4. **Enrichment of existing 12.9K leads** — Vera queue can fill email gaps