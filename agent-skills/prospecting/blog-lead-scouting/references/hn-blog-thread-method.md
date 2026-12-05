# HN Blog Thread Method — Sep 18, 2026

## Method Validated

When GitHub API is rate-limited and other APIs are blocked/dead, HN Show HN/Ask HN blog discussion threads are a viable source for finding individual bloggers.

## Process

1. Search HN Algolia API for blog-related stories ("blogging", "how to start blog", "blog audience")
2. Identify story authors from `author` field in HN story JSON
3. Visit author's personal blog (from story URL or search)
4. Extract mailto: links from about/contact pages via browser console
5. Validate and insert with source='blog-scout'

## Critical Pitfall

HN user profiles (news.ycombinator.com/user?id={username}) do NOT display email addresses. Must visit the actual personal blog about/contact page.

## Results — Sep 18 Session

| Name | Email | Blog | HN Story |
|------|-------|------|----------|
| Yury Molodtsov | yury@molodtsov.me | molodtsov.me | "How to Start Your Blog in 2023" (ymolodtsov) |
| Flavio Copes | flavio@flaviocopes.com | flaviocopes.com | "How to start a blog using Hugo" (flaviocopes) |

## Source Assessment (Sep 2026)

| Source | Status | Notes |
|--------|--------|-------|
| Reddit API | BLOCKED | Login wall |
| Twitter/X | LOGIN-WALLED | Requires auth |
| Mastodon | DEAD | All instances 403 |
| GitHub API | RATE-LIMITED | ~10-15 req before 403, no token |
| HN Blog Threads | WORKING | Yield confirmed personal emails via author blogs |
| Web Search | INEFFECTIVE | Dictionary/wiki results |
| Author/About Pages | PARTIAL | Some have mailto, most hide emails |