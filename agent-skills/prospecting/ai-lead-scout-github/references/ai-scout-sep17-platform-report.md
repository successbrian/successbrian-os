# AI Scout — Sep 17 Platform Verification + Results

## Context
User requested AI leads from Reddit, Twitter, YouTube, Quora (5-10 prospects, names+emails).

## Platform Verification (Sep 17 — LIVE TEST)

| Platform | Method | Result |
|----------|--------|--------|
| Reddit | web_search | DEAD — returns platform pages only, zero individual prospects |
| Twitter/X | web_search | DEAD — 401 without bearer token, login-walled |
| YouTube | web_search | DEAD — platform homepages only, zero user profiles with emails |
| Quora | web_search | DEAD — search backend returns nothing |
| HN Algolia | API search | WORKS — for author usernames (story_text empty for AI posts) |
| GitHub API | commit search | WORKS — real commit author emails |

## Results
- 5 HN Algolia queries -> 50 unique AI founders identified
- 50 HN authors -> GitHub commit resolution -> 17 with emails
- Quality filter: 10 final leads (rejected 4 corporate, 1 EDU, 1 bot, 3 suspicious)
- Additional: 8 leads from GitHub repo commit harvest (Chester Curme, Chetan Toshniwal, etc.)

## HN -> GitHub Workflow (Sep 17)
1. Search HN Algolia for Show HN AI stories (5 queries, 50 hits)
2. For each author username: GitHub search/commits?q=author:{username} (7s sleep — 10/min rate limit)
3. Extract commit author name + email from first non-no-reply result
4. If no GitHub commit, try HN Firebase user profile for real name
5. Quality filter: personal domain emails only (gmail, outlook, de, etc.)
6. Skip: corporate (openai, microsoft, vercel, exadel), EDU, no-reply, bots

## GitHub Harvest Notes
- Topic-based API search returned 0 results via Python requests in cron mode
- Direct repo commit queries (specific repo names) work reliably
- Recommendation: use known AI repo list + commit harvesting over topic discovery

## DB State
- 10 new people.people inserts: IDs 290640797-290640806
- 10 people.emails inserts (all ON CONFLICT DO NOTHING)