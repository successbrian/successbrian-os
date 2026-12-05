# HN Algolia Blog Prospecting Pipeline

Discovered: Sep 19 2026. Primary source for blog-scout when Reddit (403), Twitter (401/301), Mastodon (all dead), GitHub API (dead) are all blocked.

## Method

1. **HN Algolia API story search** — `https://hn.algolia.com/api/v1/search?query={urlencoded_terms}&tags=show_hn&hitsPerPage={n}`
   - Query terms: "blog monetization", "start a blog", "grow readership", "personal blog writing", "content creation blogger", "indie maker blog"
   - Returns: author username, story ID, title, URL, points, created_at
   - Use Python `urllib` (not requests) from cron — no pip installs needed

2. **HN profile visit** — `https://news.ycombinator.com/user?id={username}`
   - About field may contain email in obfuscated form: `word(a)word` = `word@word`, `DOT` = `.`
   - HN Algolia user API returns EMPTY name field — must cross-ref blog about pages

3. **Blog about/contact page visit** — visit `{url}/about`, `{url}/contact`, `{url}/email`
   - Look for mailto: links, contact forms, or email in page text
   - Some sites render email via JS only (taylor.town/email returned empty snapshot)

4. **blogs.hn/src** — `https://blogs.hn/src` — bulk directory of bloggers
   - Lists: blog URL, author real name, blog description, post counts
   - High-value discovery: Frederick Vanbrabant, Jim Grey, Adam Keys, Fausto Nunez, Yunus Aydin, Robin Haeggblom all found here

## Anti-Spam Email Decoding (HN about field)
- `AT` → `@`
- `(a)` → `@`
- `DOT` → `.`
- Example: "martinalderson AT gmail DOT com" → martinalderson@gmail.com
- Example: "Corporal.Frisk(a)gmail.com" → corporal.frisk@gmail.com

## Key Insight
HN Algolia user API returns empty name fields for ALL users. Real names come from:
1. HN about field (sometimes has name + email obfuscated)
2. Blog about pages (cross-reference with blog URL from story)
3. blogs.hn/src directory (has real names next to blog URLs)
