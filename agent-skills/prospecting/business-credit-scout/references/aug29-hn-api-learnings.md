# HN API + GitHub Commit Search Learnings — Aug 29, 2026

## §1 — numericFilters: Use 1-Year Window, Not 90-Day

**Problem:** A 90-day cutoff (ts ≈ 1780235911, May 31 2026) causes HTTP 400 from HN Algolia.
The API's indexed lookback has a limit; dates this recent fall outside it.

**Working pattern (verified Aug 29):**
```python
from datetime import datetime, timedelta

# In API call: use 1-year window (guaranteed recent, avoids 400s)
CUTOFF_TS_API = int((datetime.now() - timedelta(days=365)).timestamp())
# ~1754000000 for Aug 2025 onward

params = {
    'query': phrase,
    'tags': 'comment',
    'hitsPerPage': 200,
    'numericFilters': f'created_at_i>{CUTOFF_TS_API}',  # Works reliably
}

# Then in Python: strict 90-day filter on received hits
CUTOFF_TS_STRICT = int((datetime.now() - timedelta(days=90)).timestamp())
recent_hits = [h for h in hits if h.get('created_at_i', 0) >= CUTOFF_TS_STRICT]
```

**Why this works:**
- 1-year cutoff is safely within the API's indexed range → no 400s
- Pulling 200 hits per phrase gives enough volume to find 90-day matches after client-side filter
- HN API default sort is by relevance, not date — top hits for `my email is` are from 2015

## §2 — GitHub Commit Search: `author:` Qualifier Needs a Search Term

**Problem:** `GET /search/commits?q=author:toyji` returns 422 "Search text is required."

**Fix:** Append a dummy search term:
```python
# WRONG — 422:
requests.get("https://api.github.com/search/commits",
             params={'q': f'author:{username}', 'per_page': 5})

# CORRECT:
requests.get("https://api.github.com/search/commits",
             params={'q': f'author:{username} update', 'per_page': 5})
# GitHub requires at least one search-word; "update" is a safe generic filler.
```

Rate limit: 10 requests/minute (unauthenticated). Use `time.sleep(7)` between calls.

## §3 — HN Comment Volume by Phrase (90-Day Window, Aug 2026)

| Phrase | Hits (90-day) | Prospects Found |
|--------|-------------|----------------|
| `"founder" "email"` | 156 | 7 |
| `"my email is"` | 95 | 1 |
| `"reach me at"` | 66 | 1 |
| `"contact me at"` | 76 | 0 |
| `"email me at"` | 66 | 1 |
| `"ping me at"` | 51 | 0 |
| `"solo dev" "email"` | 1 | 0 |
| `"bootstrapped" "email"` | 1 | 0 |

**Key insight:** `founder email` (two words, NOT phrase-quoted) massively outperforms all
other phrase combinations. It catches comments referencing founders in business context —
not job postings (which `contact me at` catches), not generic mentions.

## §4 — HN API Response Shape

```
GET https://hn.algolia.com/api/v1/search?query=...&tags=comment&hitsPerPage=200&numericFilters=created_at_i>1754000000
→ {"nbHits": 85969, "hits": [
    {"objectID": "...", "author": "username",
     "comment_text": "HTML-escaped text with <p> tags",
     "story_title": "...", "story_url": "...",
     "created_at": "2026-08-28T08:29:02Z",
     "created_at_i": 1787905742, ...}
  ]}
```

Strip HTML tags before email extraction:
```python
import html
text = html.unescape(comment_text)  # &#x27; → ', etc.
```

## §5 — business_keywords Filter Calibration

Too strict (≥2 matches on original 31 keywords) kills valid 2015–2026 comments.
Use ≥1 match on 20+ keywords:
```python
BUSINESS_KEYWORDS = [
    "startup","founder","business","company","credit","loan",
    "entrepreneur","revenue","sba","capital","investor",
    "venture","seed","series","llc","sole proprietor",
    "freelance","consultant","saas","app","platform",
    "bootstrapped","side hustle","passive income",
    "build","building","launch","launching",
    "product","mvp","beta","demo",
]
```

## §6 — Show HN Stories with GitHub URLs

Recent Show HN stories (Aug 2026) from `numericFilters=created_at_i>1780000000`:

| Author | Title | GitHub |
|--------|-------|--------|
| toyji | Foundera – AI founder feedback | foundera.app |
| michael774 | CC Founder Decision Engine | github.com/michaelaz774/decision-engine |
| player08 | Founders Feed | founders-feed.com |
| shipfastcli | Founder Pass – indie dev tools | xiaohou2503687-design.github.io |

Most HN founders don't publish GitHub URLs in the story; even when they do, GitHub
profile lookups return `null` for name/email (unauthenticated limit). The Show HN →
GitHub commit search path is higher-effort but yields real names+emails.
