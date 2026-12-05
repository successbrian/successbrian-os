# Public Social Media Profile Access — June 2026

Which platforms expose public profile data (bio, follower count, username) via simple HTTP requests (curl, no login needed).

## ✅ Fully Accessible (No Auth Required)

### TikTok
- `https://www.tiktok.com/@[handle]` — Returns full profile data in HTML
- Data available: follower count, following count, total likes, video count, bio text, display name
- Example: @drstevengundry has 54,900 followers, 386 videos, 164,800 total likes
- No rate limiting observed for basic profile lookups
- Search API also works: keyword search returns matching user profiles

### Pinterest
- `https://www.pinterest.com/[handle]/` — Returns follower count, profile data
- Data available: follower count, following count, board names, pin count
- Partial — some data is JS-rendered on deeper pages

### GitHub
- `https://api.github.com/users/[username]` — Full public API
- Data: name, bio, location, followers, following, repos, company, blog URL
- No auth needed, 60 req/hr rate limit (generous for batch work)
- Best for technical/developer leads

### Reddit
- `https://www.reddit.com/user/[username]/about.json` — Full JSON API
- Data: account age, karma, post/comment history (public), bio
- No auth needed for public user data
- Good for finding people who self-identify as ex-MLM in comments

## ⚠️ Conditional (Requires Valid Session or API Key)

### Instagram
- `https://www.instagram.com/[handle]/` — curl + regex for public meta tags
- Works for PROFILE STATS (follower count, bio, display name) NO AUTH NEEDED
- Follower LIST requires login (instagrapi with valid session)
- Search API (`/web/search/topsearch/?query=`) requires valid session cookie
- Rate limits aggressively; back off to 60-min cycles when hit

### YouTube
- `https://www.youtube.com/@[handle]` — JS-rendered, no HTML content
- Subscriber count, channel data available through YouTube Data API v3 (free API key)
- SearXNG can find YouTube channels via search: `site:youtube.com @handle`
- Channel descriptions (About page) sometimes contain email/contact info

## ❌ Locked (No Public Data Access)

### X / Twitter
- Web pages are fully JS-rendered — no data in HTML
- API v2 requires OAuth (no guest tokens since Elon takeover)
- `cdn.syndication.twimg.com` no longer works
- **No viable free scraping path**

### Facebook
- Profile pages require login
- Fan pages show limited data
- Graph API requires access token
- **No viable free scraping path**

### LinkedIn
- Fully locked behind login
- Even public profiles require authentication
- **No viable free scraping path**

## Platform Search Comparison

| Platform | Profile Lookup | Keyword Search | Follower List | Rate Limit |
|----------|:---:|:---:|:---:|:---:|
| TikTok | ✅ Free | ✅ Free | ❌ | None observed |
| Pinterest | ⚠️ Partial | ✅ Free | ❌ | Low |
| GitHub | ✅ Free API | ✅ Free API | ✅ Free | 60/hr |
| Reddit | ✅ Free JSON | ✅ Free | ❌ | 60/min |
| Instagram (public) | ⚠️ Stats only | ❌ Needs session | ❌ | Aggressive |
| YouTube | ❌ JS-rendered | ✅ Via SearXNG | ❌ | Via API key |
| X/Twitter | ❌ Locked | ❌ Locked | ❌ | N/A |
| Facebook | ❌ Locked | ❌ Locked | ❌ | N/A |
| LinkedIn | ❌ Locked | ❌ Locked | ❌ | N/A |
