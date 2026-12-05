# GitHub Search API URL Encoding Fix (Aug 30 2026)

## Problem
When calling the GitHub Search API from Python via `subprocess.run(["curl", "-s", url])`,
the URL query string (e.g., `q=options trading language:rust`) contains unencoded spaces
and colons. The list-form subprocess call passes the raw URL as a single argument to curl,
but curl does NOT URL-encode it. This causes:

1. `subprocess.run(...).returncode != 0` (curl exits non-zero)
2. `result.stderr` is empty (curl `-s` suppresses errors)
3. Empty `result.stdout` → `json.loads` on empty string → `JSONDecodeError`

The script reports `[!] curl failed:` with no diagnostic info, making debugging impossible.

## Fix
Replace `subprocess + curl` with `urllib.request + urllib.parse.urlencode`:

```python
import urllib.request, urllib.parse, json

def search_github(query, page=1, per_page=30):
    params = urllib.parse.urlencode({"q": query, "page": page, "per_page": per_page})
    url = f"https://api.github.com/search/repositories?{params}"
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "options-scout-cron"
    })
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        if e.code == 403:
            print("    [!] GitHub API rate limited")
            return []
        print(f"    [!] HTTP error {e.code}: {e.reason}")
        return []
    except Exception as e:
        print(f"    [!] Request failed: {e}")
        return []
    return [(item["full_name"], item["stargazers_count"], item.get("description") or "")
            for item in data.get("items", [])]
```

### Why this works
- `urllib.parse.urlencode()` properly encodes spaces → `+` and colons → `%3A`
- `urllib.request.urlopen()` raises `HTTPError` on 4xx/5xx responses (no silent failures)
- No external binary dependency (`curl` may not be configured correctly in all environments)
- Works correctly within `execute_code` / `terminal` tool contexts where PATH may differ

## Also documented in SKILL.md Pitfalls section (Aug 30 2026)
