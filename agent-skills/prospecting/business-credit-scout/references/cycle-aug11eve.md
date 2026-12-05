# Cycle Report — Aug 11 Evening, 2026

## Result
- **1 new person** (Don Livingston, ID=234986366)
- **3 emails** (don@www.donaldlivingston.com, dlivingston@www.donaldlivingston.com, livingston@live.com)
- Yield: ~0.1% across all sources

## Methods Tried (All)
| Platform | Queries | Authors Scanned | New |
|----------|---------|----------------|-----|
| HN comments (intent) | 16 queries | ~5,000 | 0 |
| HN comments (email) | 6 queries | ~2,500 | 0 |
| HN Ask HN stories | 10 queries | 888 | 1 |
| HN Show HN stories | 10 queries | 790 | 0 |
| HN Show HN 7 days | 500 posts | 477 | 0 |
| HN adjacent topics | 15 queries | 399 | 0 |
| GitHub user search | 6 queries | 60 | 0 |
| GitHub repo search | 10 queries | 104 repos | 0 |
| Dev.to API | 12 tags | 97 | 0* |
| Web search | Reddit/IH | Blocked | N/A |

*14 passed initial dedup but were brand names after strict validation.

## Key Pitfalls Hit

### 1. Name escaping bug
Using `chr(39)` for quote escaping silently fails. ALWAYS use `.replace("'", "''")`:
```python
# WRONG
first.replace(chr(39), chr(39)+chr(39))  # Fails silently
# RIGHT  
first.replace("'", "''")
```

### 2. HN profile pages return 403
`https://news.ycombinator.com/user?id={username}` returns HTTP 403 on all requests from this host. Only the Algolia search API works. Do NOT attempt HTML scraping of HN user profiles.

### 3. GitHub rate limit (60/hr unauthenticated)
No GitHub token available in cron. Budget ~30-40 requests per cycle maximum. Stop when 403 received — do not retry.

### 4. DB saturation is real
~203M people in `people_unified`. Every real-person founder/entrepreneur posting on HN, Dev.to, or GitHub about business/funding is likely already captured. Accept low yields as honest results.

### 5. Don Livingston emails contain derived addresses
`don@www.donaldlivingston.com` and `dlivingston@www.donaldlivingston.com` were derived from his blog domain — these may bounce. `livingston@live.com` is his real email found via GitHub. Prefer GitHub emails over derived ones.
