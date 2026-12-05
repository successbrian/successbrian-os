# 2026 Reddit RSS Bypass

## The Problem
Reddit killed the unauthenticated `.json` endpoint in late May 2026. Every standard scraper now returns 403 Forbidden.

## The Bypass
Route exclusively through Reddit's `.rss` feeds with a full 2026 browser User-Agent.

```python
import feedparser
import requests

USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64; rv:125.0) Gecko/20100101 Firefox/125.0',
]

def get_reddit_headers():
    import random
    return {
        'User-Agent': random.choice(USER_AGENTS),
        'Accept': 'application/rss+xml, application/xml, text/xml',
        'Accept-Language': 'en-US,en;q=0.9',
    }

def fetch_reddit_rss(subreddit):
    url = f"https://www.reddit.com/r/{subreddit}/hot/.rss?limit=10"
    response = requests.get(url, headers=get_reddit_headers(), timeout=15)
    feed = feedparser.parse(response.content)
    # Process entries...
```

## 429 Rate Limit Handling
Reddit RSS still returns 429 from cloud IPs under heavy load. Use exponential backoff:

```python
for attempt in range(3):
    response = requests.get(url, headers=get_reddit_headers(), timeout=15)
    if response.status_code == 429:
        wait = 15 * (attempt + 1)  # 15s, 30s, 45s
        time.sleep(wait)
        continue
    # Process response...
```

## Pitfall
If persistent 429s occur, the source IP may need a residential proxy. The RSS approach bypasses the API 403 wall but does NOT bypass IP-based rate limiting.