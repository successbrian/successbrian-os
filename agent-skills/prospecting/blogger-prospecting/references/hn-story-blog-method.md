# HN Story Blog About Page Method

Validated Sep 17 2026 cron session. Extended Sep 19 2026. Used when all API sources fail (Mastodon 403, GitHub rate-limited, Reddit BLOCKED).

## Pipeline

1. **HN Algolia API via Python urllib** (NOT browser_navigate, NOT execute_code) — story search for blog-intent terms
2. **Check HN user profiles** via `/v1/users/{handle}` for emails in about fields — PRIMARY check before visiting external pages
3. Visit each story domain's about/contact page → extract mailto: links as secondary confirmation
4. Validate: personal name + personal email domain

## HN Algolia API Queries

Use `query=` parameter, NOT `q=` (q= returns HTTP 400):

```python
# Write to /tmp/hn_story_search.py, run via terminal()
import urllib.request, json
url = "https://hn.algolia.com/api/v1/search?query=" + urllib.request.quote("how to start a blog") + "&tags=story&hitsPerPage=8"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=10) as r:
    d = json.load(r)
for hit in d.get("hits", []):
    author = hit.get("author", "")
    url_field = hit.get("url", "")
    title = hit.get("title", "")
    if url_field and "hn" not in url_field:
        print(f"{author}: {title[:60]} | {url_field[:80]}")
```

## HN User Profile Check (PRIMARY method for cron runs)

```python
import urllib.request, re
for handle in [story_author_handles]:
    url = f"https://hn.algolia.com/api/v1/users/{handle}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=5) as r:
        d = json.load(r)
    about = d.get("about", "")
    emails = re.findall(r'[\w\.\-+]+@[\w\.\-]+\.\w+', about)
    if emails:
        print(f"{handle}: {emails}")
```

**Important**: HN user profiles have a LOW but non-zero email rate (~17% as of Sep 19 2026). Systematic scan of 30+ HN story author profiles found 5 with usable emails: davidw@dedasys.com, hi@aavash.com, me@joaonmatos.com, jason@expatsoftware.com, tom.snyder627@gmail.com. DO NOT skip HN profile checks — scan ALL story authors, not just high-karma ones. Emails may be embedded after HTML entities (e.g., `<p>` tags). This is faster than visiting external about pages and should be checked FIRST.

**Note**: HN Algolia user search endpoint (`/v1/users?query=X`) returns 404. Do NOT use. Use `/v1/users/{handle}` for individual profile lookups only.

## Visit Story Blog Domain

For each story URL, try these paths on the domain:
- `/about/`
- `/contact/`
- `/` (homepage footer)
- `/team/`
- `/authors/`

Extract mailto: links via browser_navigate or Python urllib.

## Proven Results (Sep 17 2026)
- Clint McMahon <clintmcmahon@pm.me> — clintmcmahon.com/about — HN story "AI Killed My Blog Traffic" (speckx, 4pts)
- Nick Janetakis <nick.janetakis@gmail.com> — nickjanetakis.com/about — HN story author
- Alexey Guzey <alexey@guzey.com> — guzey.com/contact — HN story author

## Proven Results (Sep 19 2026 — HN Profile Method)
- David Welton <davidw@dedasys.com> — HN profile davidw — HN karma 68,918 — book review blog
- Aavash <hi@aavash.com> — HN profile aavshr — HN karma 497 — personal website aavash.com
- João Matos <me@joaonmatos.com> — HN profile joaonmatos — HN karma 134 — programming blog
- Jason Kester <jason@expatsoftware.com> — HN profile jasonkester — HN karma 23,132 — long-time blogger
- Tom Snyder <tom.snyder627@gmail.com> — HN profile thsnyder — HN karma — — tomsnyder.blog

## HN Algolia Intent Queries (rotated by session)
```python
INTENT_QUERIES = [
    "how to start a blog", "make money blogging", "grow your blog",
    "blogging for beginners", "blog monetization", "start a blog 2026",
    "show HN personal blog", "blog revenue", "indie hacker blog",
]
```

## Known Dead End
- **browser_navigate on hn.algolia.com URLs** — returns empty form (single checkbox). Zero data. DO NOT USE.
- **HN user profile pages via browser** — also empty/no emails.
- **HN Algolia user search by query** (`/v1/users?query=X`) — returns 404. DO NOT USE.

## DB Insert Notes
- **psql output parsing** — use `-t -A` flags when extracting IDs via subprocess in Python: `psql -t -A -c "SELECT id FROM ..."` returns clean values without padding. Without these flags, `stdout.strip().split('\n')[-1]` returns whitespace strings, not IDs.
- **`execute_code` blocks subprocess in cron mode** — all DB insert scripts must be written to `/tmp/xxx.py` and run via `terminal()`.
