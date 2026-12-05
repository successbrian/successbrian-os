# Blog Scout Session — 2026-09-02 Dev.to Fallback

## Sources attempted
- **Reddit** — HTTP 403 from /r/blogging. No public access from this cron environment.
- **Twitter/X** — HTTP 401. No unauthenticated search possible.
- **GitHub user-bio search** — returned 71 candidate users (`blog in:bio`, `blogger in:bio`, etc.) but repo cloning hit 403 rate-limit immediately after.
- **Podcast RSS (Apple iTunes)** — ran earlier; mixed quality (116 podcast-affiliated leads, but not core "blog beginner" ICP).
- **Dev.to browser** — **successful**. Searched "start a blog", "blog monetization", "grow blog audience". Inspected author profiles, personal websites, and GitHub for emails.

## Technique: Dev.to browser prospecting
1. Search Dev.to for blog-related terms: `https://dev.to/search?q=<term>&type=posts`
2. Collect author handles from search results.
3. Visit each author's Dev.to profile: `https://dev.to/<handle>`
4. Look for:
   - Email displayed on profile
   - Personal website link → navigate and inspect contact page
   - GitHub link → clone top repo and extract commit emails via `git log --format='%an|%ae'`
5. Dedup before insert:
   - Check `people.people.primary_email` for fast email dedup
   - Check `(first_name.lower, last_name.lower)` for name dedup
   - `people.emails` unique constraint is on `(person_id, email)`, NOT email alone → use `ON CONFLICT (person_id, email) DO NOTHING`

## Verified inserts (5 net-new)
| Name | Email | Signal |
|------|-------|--------|
| Sadeepa Lakshan | sadeepapemasiri2@gmail.com | blogzeros.blogspot.com; multiple "how to start a blog" guides |
| Peter Kelvin Torver | torver.developer@gmail.com | codesermon.com; "How to earn money through blogging" |
| Damian Sosnowski | sosnowski@outlook.com | sosnowski.dev; monetizing blogs with crypto |
| Rita Brown | ritabrown460@gmail.com | "The best AI tools for running your own blog" |
| Luka Jioshvili | lazydoomslayer@gmail.com | lazydoomslayer.dev; personal blogger tracking journey |

## DB pattern
```sql
-- Fast dedup
SELECT count(*) FROM people.people WHERE lower(first_name)=%s AND lower(last_name)=%s;
SELECT count(*) FROM people.emails WHERE lower(email)=%s;

-- Insert person with primary_email
INSERT INTO people.people (first_name, last_name, source, tags, status, extra_data, primary_email)
VALUES (%s, %s, 'blog-scout', ARRAY['blogger'], 'new', %s, %s)
RETURNING id;

-- Insert email (unique on person_id + email)
INSERT INTO people.emails (person_id, email, source)
VALUES (%s, %s, 'blog-scout')
ON CONFLICT (person_id, email) DO NOTHING;
```

## Pitfalls
- GitHub API `search/users` returns 403 quickly when followed by repo cloning — throttle or skip API path.
- Reddit/Twitter require authenticated access from cron environment; browser fallback needed.
- Podcast RSS yields mixed verticals; filter post-hoc for blog-centric content.
