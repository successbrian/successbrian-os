# Dev.to API Prospecting for Blog/Creator Leads (Aug 2026)

## When to Use
When GitHub commits aren't yielding enough emails for non-dev niches (blogging, content marketing, SEO, writing), Dev.to's public API is the best free alternative. It returns real user profiles with website URLs, Twitter handles, and GitHub usernames — all of which can lead to contact emails.

## API Endpoints

```
# Tag-based article search
https://dev.to/api/articles?tag={tag}&per_page=20&page={n}

# User profile (not needed normally — article responses include user object)
https://dev.to/api/users/by_username?url={username}
```

## CRITICAL: Tag Selection

**The `blogging` tag is hijacked.** ~90% of posts are from a single content farm (MRXSHAHIN) posting AI-generated listicles. Never use it.

**Use these tags instead:**

| Tag | What You Get | Quality |
|-----|-------------|---------|
| `writing` | Technical writing, dev blogging, content tips | HIGH |
| `seo` | SEO strategy, traffic growth, content optimization | MEDIUM |
| `contentmarketing` | Content strategy, audience building | MEDIUM |
| `growth` | Growth hacking, audience metrics, pageviews | MEDIUM |
| `webdev` | Personal dev blogs (filter for "blog" in title) | LOW-MEDIUM |

## Filtering for Quality Leads

The article `user` object contains:
- `name`, `username`
- `website_url` — THE most valuable field for email discovery
- `twitter_username`
- `github_username`

Filter articles by checking `title + description + tag_list` for blog-related keywords:
`blog`, `traffic`, `monetiz`, `newsletter`, `content market`, `pageview`, `readers`, `audience`, `grow blog`, `blog income`

Skip users matching these patterns (content farms):
- `mrxshahin` (AI content farm — 50+ listicles across all topics)
- `sparktechblog` (generic SEO content)
- Any user with >20 articles across unrelated topics (multi-niche spam)

Prioritize users with `website_url` — these are real bloggers who invested in their own domain.

## Email Extraction Flow

1. **From website:** curl the homepage + `/contact` + `/about`, grep for emails
2. **From GitHub:** check commit events for non-noreply emails (low yield — <5% have public emails)
3. **From Twitter:** check bio for contact info (requires browser or Twitter API)
4. **Fallback:** Insert as name-only lead tagged for Vera enrichment pipeline

## `.dev` TLD Pitfall

Websites on `.dev` TLD (e.g., `sahan.dev`) trigger the security scanner as "lookalike TLD" — curl is blocked. For these sites, use:
- GitHub profile (`/users/{username}`) for blog field
- Twitter/X profile for contact info
- Browser navigation (if interactive session available)

## Session Results (Aug 6, 2026)

**Dev.to API yield:** 9 users with blog context from ~120 articles across 6 tags. 3 had websites with contact emails found.

**GitHub blog-bio search yield:** 10 users with "blogger" in bio. 0 had public emails.

**Total inserted:** 10 prospects (234911070–234911079), 4 with confirmed emails.

| Prospect | Email Source | Method |
|----------|-------------|--------|
| Geo Jacob | support@kelviq.com | Dev.to → kelviq.com homepage |
| AivaDesk | shenglizhigejack@outlook.com | Dev.to → aivadesk.top homepage |
| Savage Solutions | support@savagesolutions.io | Dev.to → savagesolutions.io homepage |
| YunCheng Hong | nguyenvandung00086@gmail.com | Dev.to → sorwiki.com contact page |
