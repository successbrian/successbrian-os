# Blog Prospecting via HN Algolia

Validated workflow (Sep 18 2026) for finding bloggers with names + emails.

## Primary Approach
1. HN Algolia story search with blog-intent queries
2. Extract story authors → check HN profiles for emails
3. Navigate to blog about/contact pages → extract mailto links
4. Insert into people.people + people.emails (source='blog-scout')

## HN Algolia Blog-Intent Search Queries
- "how to start a blog"
- "start a blog 2026"
- "grow your blog audience"
- "blog monetization"
- "start blogging"
- "monetize blog"
- "blog traffic tips"
- "blog for beginners"

## Channel Status (Sep 19 2026)
- HN Algolia: PRIMARY — story search works, profiles have occasional emails
- Reddit: 403 BLOCKED
- Twitter/X: 401/301 BLOCKED
- Mastodon: ALL 403 BLOCKED
- GitHub API: DEAD (rate-limited)
- Blog about/contact pages: HIT OR MISS (Cloudflare blocks some)

## Key Pitfalls
- HN Algolia profile email checks have ~0% yield for blog authors
- Blog about/contact pages are the PRIMARY email source
- DO NOT guess full names from partial data (e.g., "timaro on gmail" -> reject)
- Emails at generic domains (mukba.ng, etc.) are site emails, NOT personal
- HN story search yields 50-100+ authors per query batch; prioritize high-karma authors

## HN Profile Email Patterns
- "You can contact me at X @ Y.com" in about field -> VALID
- "reach me at" + email -> VALID
- Email in urls field -> sometimes present, check carefully
