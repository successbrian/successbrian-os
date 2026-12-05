# HTTP 429 Rate-Limit Backoff for API-Based Scrapers (Aug 30, 2026)

## Context

Not all scrapers use Playwright/browser contexts. Some API-based scripts (e.g. eBay Browse API, search APIs) use `urllib.request` directly. These hit HTTP 429 "Too Many Requests" — and without backoff, they silently fail and send 0 alerts.

## The Problem

`dl360_snipe_alerts.py` (DealsDesk eBay sniper script) made 8 API calls per cycle with no retry/backoff logic. When eBay returned 429, the script logged `Search error: HTTP Error 429: Too Many Requests` 8 times and sent **0 alerts**. No backoff, no retry, no circuit-breaking.

Additionally, the original `_search_ebay` function had **dead code**: an unreachable second `try/except` block after a `return []` (the first `try/except` always returned or raised).

## The Fix

### 1. Add imports

```python
import time
import urllib.error  # NOT auto-imported with urllib.request
```

### 2. Replace the bare try/except with exponential backoff

```python
def _search_ebay(token, url):
    max_retries = 3
    for attempt in range(max_retries):
        try:
            req = urllib.request.Request(url, headers={
                "Authorization": f"Bearer {token}",
                "X-EBAY-C-MARKETPLACE-ID": "EBAY_US"
            })
            ctx = ssl.create_default_context()
            with urllib.request.urlopen(req, timeout=15, context=ctx) as resp:
                return json.loads(resp.read()).get("itemSummaries", [])
        except urllib.error.HTTPError as e:
            if e.code == 429:
                # Rate limited — exponential backoff
                wait = 5 * (2 ** attempt)  # 5s, 10s, 20s
                print(f"HTTP 429 rate limited, backing off {wait}s (attempt {attempt+1}/{max_retries})")
                time.sleep(wait)
            else:
                # Non-rate-limit HTTP error — return immediately, no retry
                print(f"Search error: {e}")
                return []
        except Exception as e:
            # Network/other errors — no retry
            print(f"Search error: {e}")
            return []
    print("Exhausted retries after 429 rate limiting")
    return []
```

### 3. Key design decisions

| Decision | Rationale |
|----------|-----------|
| `urllib.error.HTTPError` not generic `Exception` | Need to inspect `e.code` to distinguish 429 from 500/other |
| Backoff: `5 * (2 ** attempt)` = 5s, 10s, 20s | Exponential growth avoids hammering the API; 3 retries = max ~35s total wait |
| Non-429 errors return immediately | 500/Server errors are transient but not rate-limit-related; don't waste cycles retrying |
| Generic `Exception` after HTTPError | Catches connection timeouts, DNS failures — return `[]`, no retry (these need different handling) |
| Dead code removed | Original had duplicate unreachable try block after `return []` — cleaned up |

## Verification

Ad-hoc test script (`/tmp/hermes-verify-ratelimit-backoff.py`) confirmed:
- HTTP 429 → retried with 5s, 10s backoff; succeeds if rate limit clears by 3rd attempt
- Persistent 429 → 3 retries exhausted, returns `[]`, sleeps 5+10+20=35s
- HTTP 500 → returns `[]` immediately, 1 call, no sleep
- Single `_search_ebay` definition (dead code confirmed removed)
- `import time` and `import urllib.error` both present

Test pattern for any HTTP API scraper:
```python
from unittest.mock import patch, MagicMock
import urllib.error

def make_mock(fail_times, fail_code=429):
    calls = [0]
    def mock(req, timeout, context):
        calls[0] += 1
        if calls[0] <= fail_times:
            raise urllib.error.HTTPError('url', fail_code, 'err', {}, None)
        resp = MagicMock()
        resp.read.return_value = json.dumps({'itemSummaries': []}).encode()
        resp.__enter__ = lambda s: s
        resp.__exit__ = lambda s, a, b, c: None
        return resp
    return mock, calls
```

## Applies To

Any scraper using `urllib.request.urlopen` for HTTP API calls (eBay, Amazon, etc.) — NOT for Playwright browser scrapers (those use the Cloudflare avoidance layers above). When porting the pattern, adjust `max_retries` and base backoff (`5s`) based on the API's documented rate limit (some APIs reset after 60s, some after 1s).
