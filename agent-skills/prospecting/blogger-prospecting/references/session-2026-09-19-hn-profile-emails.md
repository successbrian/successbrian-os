# HN Algolia User Profile Email Discovery — Sep 19, 2026

Validated method: HN Algolia `/v1/users/{handle}` API returns `about` field with personal emails for many users. This is the PRIMARY email discovery method for blog-scout — check user profiles BEFORE visiting blog about pages.

## Confirmed Email Patterns in HN About Fields

| HN Handle | HN Karma | Email | Personal Domain |
|-----------|----------|-------|-----------------|
| rukshn | 3231 | rukshan@ruky.me | ✓ ruky.me |
| davidw | 68918 | davidw@dedasys.com | ✓ dedasys.com |
| aavshr | 498 | hi@aavash.com | ✓ aavash.com |
| timdaub | 2178 | tim@daubenschuetz.de | ✓ daubenschuetz.de |
| deng | 2202 | hi@den.dev | ✓ den.dev |
| FLpxpyJ | 355 | hi@foreverliketh.is | ✓ foreverliketh.is |
| memorable | 16838 | hn@dht.anonaddy.me (masked relay) | relay |

## Acceptance Rules (confirmed across multiple sessions)
- **ACCEPT**: hi@, h@, firstname@ — personal domain emails in about field
- **REJECT**: contact@, admin@, info@, support@, noreply@ — role/relay
- **REJECT**: users.noreply.github.com — GitHub auto-generated relay
- **REVIEW**: anonaddy.me masked emails — valid but masked; let enrichment handle

## Script Pattern

```python
import urllib.request, json, re
url = 'https://hn.algolia.com/api/v1/users/{handle}'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req, timeout=5) as r:
    data = json.loads(r.read())
about = (data.get('about') or '').replace('&#x27;', "'").replace('&#x2F;', '/').replace('&lt;', '<').replace('&gt;', '>')
emails = re.findall(r'[\w.+-]+@[\w-]+\.[\w.-]+', about)
```

## Workflow Integration

1. Search HN Algolia stories: `query={term}&tags=story&hitsPerPage=10`
2. For each story author handle, check `/v1/users/{handle}` about field
3. If email found → validate domain → insert into people.people + people.emails
4. If no email → visit blog about/contact page via browser_navigate
5. If blog blocks bots → HN about field often has email even when blog doesn't

## Key Insight
HN user about fields are underused. Many bloggers have personal emails in their HN about that aren't on their blog about pages (bot detection). Always check HN profile first, then blog.
