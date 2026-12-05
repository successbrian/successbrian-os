# Dev.to Blog-Scout Pattern (Aug 27, 2026)

## Use When

The `blog-scout` cron (or any blog/content/SEO/new-blogger niche) needs fresh leads, and the proven paths (GitHub clone on blog-platform repos, web_search) have plateaued. Dev.to's public REST API returns rich user data — including `website_url`, `twitter_username`, and `github_username` — and the article corpus has heavy overlap with the new-blogger persona.

This is **complementary** to `references/blogging-github-queries-v2.md` (which clones blog-platform repos for contributor emails). The dev.to approach mines *users who write blog-related posts on dev.to*, not *users who contribute to blog platforms on GitHub* — different persona entirely.

## API Endpoints

```
# Tag-based article search
https://dev.to/api/articles?tag={tag}&per_page=30

# User profile (rarely needed — articles include user object)
https://dev.to/api/users/by_username?url={username}
```

No auth, no rate limit observed at per_page=30. Multi-tag sweeps cost ~1s per tag.

## Tag Selection — What's Hijacked vs What's Gold

**Hijacked / poisoned (skip or filter hard):**
- `blogging` — heavy content-farm pollution (MRXSHAHIN), but real bloggers still slip through. Filter aggressively.
- `norhan_elsaid_fbb9a1ef53c` — 10+ AI-generated Arabic real-estate listicles per day, dominates several tags
- `sph_566b75c13a652ea80fb50` — tons of medical listicles
- `mrxshahin` — 50+ AI listicles across every tag

**High-yield tags for blog-scout persona:**
| Tag | What you get | Typical yield per 30 |
|-----|--------------|----------------------|
| `blogging` | New-blogger guides, monetize, traffic | 5-10 real after filter |
| `newblogger` | "Why I started", "first post", "beginner journey" | 5-8 |
| `blogger` | SEO, Adsense, Blogger.com guides | 3-5 real |
| `blog` | Generic blog topics | 5-10 real after dedup |
| `bloggingtips` | Actionable blog advice | 3-5 |
| `bloggingjourney` | First-person "I started a blog" stories | 3-5 |
| `blogstrategy` | Monetize, grow, niche selection | 3-5 |
| `blogsetup` | WordPress/Substack/Medium setup | 3-5 |
| `medium` / `substack` / `wordpress` / `wix` | Platform-specific content | 2-4 each |
| `contentcreator` / `creator` / `creator-economy` | Broader content-persona | 5-8 |

**Strategy:** query the persona-specific tags (`newblogger`, `bloggingjourney`, `blogsetup`, `blogstrategy`) first — they have the highest signal-to-noise. Then sweep the platform tags (`medium`, `substack`, `wordpress`) for cross-platform bloggers.

## Filtering for Quality Leads

The article `user` object contains:
- `name` (display name, often real)
- `username` (handle, unique)
- `website_url` — most valuable field, the blogger's own domain
- `twitter_username`
- `github_username`

**Title filter (must match at least one):**
`start`, `grow`, `monetize`, `subscriber`, `new blog`, `first blog`, `my blog`, `i started`, `launch`, `blogging journey`, `how to blog`, `blogging tips`, `beginner blog`, `first post`, `content creator`, `creator economy`, `new blogger`, `newbie blog`, `blog setup`, `blog post`, `blog traffic`, `writing a blog`, `how to write`, `start writing`, `my writing`, `first article`, `blog income`, `newsletter`, `audience`

**Quality gates (require all):**
- `name` and `username` present
- At least one of: `twitter_username`, `github_username`, `website_url` (else no contact path)

**Skip list (verified content farms — Aug 27 2026):**
- `mrxshahin`, `sparktechblog`, `blogiantic` — multi-tag AI listicle farms
- `vijaykumar_b6171cad959365` (Sairaa Studio) — generic, but the website field is real (insert, don't skip)
- Any user with >10 articles in a single tag with similar titles

## Email Extraction Flow (Three-Tier)

### Tier 1: GitHub `search/commits?q=author:{handle}` (PRIMARY)

For users with `github_username` set, this is the highest-yield technique discovered this session — got 8 real emails in ~5 minutes.

```python
import urllib.request, json
u = f"https://api.github.com/search/commits?q=author:{handle}+sort:committer-date&per_page=10"
req = urllib.request.Request(u, headers={
    'User-Agent': 'Mozilla/5.0',
    'Accept': 'application/vnd.github.cloak-preview',  # REQUIRED — without this, 404
})
with urllib.request.urlopen(req, timeout=15) as r:
    j = json.loads(r.read())
emails = []
for item in j.get('items', []):
    em = (item.get('commit', {}) or {}).get('author', {}).get('email')
    if em and 'noreply.github.com' not in em and em not in emails:
        emails.append(em)
```

**Why this works when the per-repo git-log approach doesn't:** dev.to users commit to their *own* repos (the website projects, the side projects, the blog itself) which you don't know the names of. Searching commits by GitHub author pulls their email from across their whole commit history, no repo knowledge needed. The `noreply.github.com` filter is critical — most modern GitHub users have web-flow commits under that domain which would otherwise dominate.

**Quota:** Each search call costs 1 API request against the 60/hr unauthenticated budget. Batch dev.to users by GH-handle presence, then sweep all in a single pass. 8 emails = 8 successful searches + a few 404s (no commits for that handle) = ~12-15 quota.

### Tier 2: GitHub bio grep (free, low yield)

For users WITHOUT a `github_username` (but who have a profile elsewhere), the `/users/{login}` bio field sometimes contains an email. Already documented in the main SKILL.md Step 0. Cost: 1 API call per user.

### Tier 3: Medium handle proxy (no email)

For users from Medium (via the Medium tag RSS pipeline at `/feed/tag/{blogging,new-blogger,...}`) who have no email exposed anywhere, insert with the handle as proxy: `heli.desai010905@medium.com`. Document in `extra_data->src_detail` so enrichment can resolve later. This is the **insertion** step, not a real email — enrichment must replace it.

## Step-by-Step Session Workflow (Aug 27, 2026)

```python
# 1. Sweep dev.to tags
tags = ['blogging', 'blogger', 'blog', 'newblogger', 'writing',
        'contentcreator', 'blogsetup', 'blogstrategy', 'medium',
        'substack', 'wordpress', 'wix', 'firstpost']
prospects = []
for tag in tags:
    j = fetch_json(f"https://dev.to/api/articles?tag={tag}&per_page=30")
    for art in j:
        user = art.get('user', {}) or {}
        if not (user.get('github_username') or user.get('website_url')
                or user.get('twitter_username')):
            continue
        if blog_keyword_match(art.get('title', '')):
            prospects.append({...})

# 2. For each with github_username, search commits
for p in prospects:
    if p['github_username']:
        emails = search_commits_by_author(p['github_username'])
        p['email'] = emails[0] if emails else None

# 3. Insert via DO block (see main SKILL.md Step 5)
psycopg2_execute_many(prospects, source='blog-scout')
```

**Aug 27 2026 results:**
- 137 raw prospects from 12 tags
- 12 had GitHub usernames
- 8 yielded real emails via `search/commits` (`tejashankar473@gmail.com`, `angadsingh.11.09.2002@gmail.com`, `amberbdr781@yahoo.com`, `hung.tran@joiha.com`, `kathrynlpond@gmail.com`, `drewg2009@gmail.com`, `chukaezem@gmail.com`, `openstripeai@gmail.com`)
- 10 inserted with Medium-handle proxy
- **Total: 18 inserted in ~5 minutes, 8 with real verified emails**

## Session Results (Aug 27, 2026)

| Name | Email | Method |
|------|-------|--------|
| Alex Kane | openstripeai@gmail.com | search/commits q=author:flowkithq |
| Teja Jayashankar | tejashankar473@gmail.com | search/commits q=author:T4690 |
| Angad Singh | angadsingh.11.09.2002@gmail.com | search/commits q=author:Angad-2002 |
| Amber Bdr Kharka | amberbdr781@yahoo.com | search/commits q=author:amberbdr789 |
| Steven Tran | hung.tran@joiha.com | search/commits q=author:joiha-steven |
| Kate Pond | kathrynlpond@gmail.com | search/commits q=author:Oh-KPond |
| Drew Gallagher | drewg2009@gmail.com | search/commits q=author:drewg2009 |
| Chuka Ezem | chukaezem@gmail.com | search/commits q=author:notchuks |

10 more (Heli Desai, Charlatte Bailey, blueflower Notes, Newbiz Spark, Farida Kabir, Mian Osman, Bella Oswald, Tausif Aghariya, Rafia Naseem, Aditya Ranjan) inserted with Medium handle proxy pending enrichment.

## Pitfalls (Aug 27 specific)

- **Medium 403 on `/about` and post pages.** All curl attempts to medium.com return 403 with browser-like UA. The `/feed/tag/{tag}` RSS is the only Medium endpoint that responds — use that as the only Medium touchpoint. Inserting with `{handle}@medium.com` proxy and routing to Vera enrichment is the workaround.
- **Substack search returns 0 results.** The `/api/v1/publication/search?query=blogging` endpoint returns 200 OK with empty `results` array regardless of query. Substack has a discover page but the public JSON API behind it isn't usable for prospect extraction.
- **Reddit RSS throttled.** 10+ attempts to fetch r/blogging RSS via Reddit's official `.rss` endpoint returned 429. Old.reddit `/comments` pages returned 403. Skip Reddit for blog-scout; dev.to + Medium tag RSS is the replacement.
- **web_search confirmed dead for blog persona (Aug 27, second confirmation).** 8 web_search calls via SearXNG (`localhost:8888` and Bing backend) for blog-related queries returned only Instagram/Wikipedia/Google News homepage pages. The earlier pitfall in the main SKILL.md ("web_search dead for non-tech niches") was confirmed again — do not waste quota.
- **Cloudflare 403 on all Reddit subdomains.** /r/Blogging, /r/blogging, /r/Bloggers, /r/juststart, /r/sidehustle, /r/passive_income, /r/Entrepreneur, /r/IMadeThis, /r/bloggingforbeginners all blocked. Reddit is a dead end without an authenticated session.
- **`created_date` filter on `people.people` returns 0 immediately after insert.** The `created_date` column on `people.people` is not auto-populated by default INSERTs — only `id` and the manual fields land. Use `id > {max_id_seen}` or check the source string filter for verification. Don't rely on `created_date > NOW() - INTERVAL '10 minutes'` for "what did this run just insert" verification.
- **Medium 429 on rapid RSS polls.** Three `/feed/tag/{tag}` calls within 2 seconds can return 429. Add `time.sleep(2)` between fetches; the 8-tag sweep runs in ~16 seconds.
- **GitHub search/commits Accept header required.** Without `Accept: application/vnd.github.cloak-preview`, the search endpoint returns 404. The header is what enables the commit search API (it's still in preview status). Add to every search call.
- **Bing search returns mostly noise.** Bing's search API for blog-related queries returns Instagram, Wikipedia, and Google News homepages. The signal in Bing is buried under unrelated `bing.com` results that get surfaced as "best matches". Skip Bing entirely; use the dev.to + Medium RSS feeds instead.

## Related

- `references/devto-api-prospecting.md` — older dev.to patterns for non-blog niches
- `references/blogging-github-queries-v2.md` — blog-platform git clone (complementary technique for this niche)
- Main `SKILL.md` Step 5 — batch insert pattern, updated to include `extra_data->topic` field
