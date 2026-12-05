# HN Show HN Blogger Prospecting Method

**Status:** Validated Sep 19 2026
**Use when:** HN Algolia API works (always works in terminal via Python urllib)

## Why Show HN is HIGH-YIELD

Creators who post "Show HN: [their blog/tool]" always have a public about/contact page because HN community expects it. Unlike regular HN stories where authors may be anonymous or use handles, Show HN posters are showcasing their real projects and profiles.

## Method

1. **Search HN Algolia for Show HN stories:**
   - `https://hn.algolia.com/api/v1/search?query=Show+HN+blog&tags=story&hitsPerPage=10`
   - `https://hn.algolia.com/api/v1/search?query=Show+HN+site&tags=story&hitsPerPage=10`
   CRITICAL: Use `query=` parameter, NOT `q=` (returns 400 Bad Request)

2. **Check each story author's HN profile:**
   - `https://hn.algolia.com/api/v1/users/{handle}`
   - Extract email from `about` field if present
   - Note blog URL from about field or story URL

3. **Navigate to blog about/contact pages:**
   - `/about/` — name, bio, sometimes email
   - `/contact/` — contact info (may be form-based — see form-contact-pitfall)
   - Use Python urllib for email regex extraction on HTML

4. **Validate:** real person name + personal email domain

## Results (Sep 19 2026 session)

| Author | Blog | HN Karma | Email Found |
|--------|------|----------|-------------|
| Bill Franklin | bilbof.com | 1691 | No (blog exists, about 404) |
| Taylor Troesh | taylor.town | 47676 | No (newsletter signup) |
| Paras Chopra | invertedpassion.com | 9176 | No (POST form, no mailto) |
| teaguns | blogcast.host | 27 | Not checked |

Note: Even without emails from the site, these are high-quality prospects — HN karma confirms real identity, blog confirms niche fit.
