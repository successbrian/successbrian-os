# HN Algolia URL Encoding Recipe

Use when querying HN Algolia API from Python scripts. Raw queries with spaces/quotes fail silently.

## Minimal Working Example

```python
import urllib.request, urllib.parse, json

HEADERS = {'User-Agent': 'BS-OS-CreditScout/1.0'}

def query_hn(keyword, hits=15):
    q = urllib.parse.quote(f'"show hn" {keyword}')
    url = f"https://hn.algolia.com/api/v1/search?query={q}&tags=story&hitsPerPage={hits}"
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read()).get('hits', [])

# Usage
stories = query_hn('SaaS tool 2026')
print(f"Found {len(stories)} stories")
```

## Key Point

If `len(results) == 0`, check the URL construction BEFORE assuming no data exists.
The API returns HTTP 200 with an empty hits array when the query is malformed.
