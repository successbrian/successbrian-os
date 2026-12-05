# Social Platform Access — Free Scraping Cheat Sheet

As of June 2026. Tested on K11-Alpha.

## ✅ WORKS — Public Profile Data via curl

| Platform | Endpoint | Data Available |
|----------|----------|---------------|
| TikTok | `tiktok.com/@username` | followerCount, followingCount, heartCount, videoCount, bio text |
| Pinterest | `pinterest.com/username` | Follower count, pin count, board count |
| Reddit | `reddit.com/user/username/about.json` | Full name, bio, karma, account age, verification status |
| GitHub | `api.github.com/users/username` | Name, bio, location, followers, repos, email (if public) |

## ⬜ LIMITED — Works Sometimes

| Platform | Notes |
|----------|-------|
| Instagram | `instagram.com/username` → works when NOT rate-limited. `og:description` for follower/posts. `__INITIAL_STATE__` JSON for rich data (bio, category, link-in-bio). Session cookie needed for search API. |
| YouTube | `youtube.com/@channel` → JS-rendered. No data in HTML. Free API key needed for structured data. |

## ❌ LOCKED — No Free Public Access

| Platform | Why |
|----------|-----|
| X/Twitter | Full SPA, no server HTML. Guest API tokens disabled. OAuth required. |
| Facebook | Login wall. JS-rendered. |
| LinkedIn | Bot protection. Login wall. |

## TikTok Scraping Recipe

```bash
curl -s --max-time 10 "https://www.tiktok.com/@drstevengundry" \
  -H "User-Agent: Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36" \
  | grep -oP 'followerCount[^,]+|followingCount[^,]+|heartCount[^,]+|videoCount[^,]+'
# Output: followerCount":54900
#         followingCount":8
#         heartCount":164800
#         videoCount":386
```

## Pinterest Scraping Recipe

```bash
curl -s --max-time 10 "https://www.pinterest.com/username/" \
  -H "User-Agent: Mozilla/5.0" \
  | grep -oP 'follower_count["\:]\d+'
```

## Reddit Profile API Recipe

```bash
curl -s "https://www.reddit.com/user/username/about.json" \
  -H "User-Agent: Mozilla/5.0 (by /u/your_bot_name)" \
  | python3 -c "import json,sys; d=json.load(sys.stdin)['data']; print(f\"{d.get('subreddit',{}).get('title','')} — {d.get('subreddit',{}).get('public_description','')[:100]}\")"
```

## Instagram Search API (Requires Valid Session)

```bash
# Needs session cookie from instagrapi/instaloader login
curl -s "https://www.instagram.com/web/search/topsearch/?query=health+coach" \
  -H "Cookie: sessionid=..." \
  -H "X-IG-App-ID: 936619743392459" \
  -H "User-Agent: Mozilla/5.0"
# Returns JSON: users[].user.{username, full_name, follower_count, biography, is_verified, is_business}
```
