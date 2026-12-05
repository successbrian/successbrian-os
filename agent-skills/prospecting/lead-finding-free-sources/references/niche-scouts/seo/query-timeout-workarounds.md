# DuckDuckGo Timeout Workarounds for SEO Searches

## Problem
DuckDuckGo search backend times out on complex multi-operator queries with many terms or operators.

## Error Pattern
```
DuckDuckGo search failed: Request timed out: ConnectTimeout('timed out')
```

## Solution Strategies

### 1. Use Simpler Queries
Instead of:
```
"SEO help needed" "SEO consultant" "ranking" site:reddit.com OR site:twitter.com
```

Use:
```
site:reddit.com intitle:help intitle:seo
"SEO consultant" "hiring"
```

### 2. Single-Site Focus
Break down multi-site searches into individual site queries:
- `site:reddit.com "SEO help"` 
- `site:linkedin.com "SEO consultant"`
- Each query separate, not combined

### 3. Reduce Result Count
Lower the limit parameter to reduce timeout risk:
- `limit=5` instead of `limit=10`
- Focus on fewer, higher-quality results

### 4. Retry with Different Backend
If DuckDuckGo fails repeatedly, the web_extract tool may work as a fallback for specific URLs (though it has its own limitations with extracting content).

### 5. Combine Search Results
Run multiple simpler searches and combine results rather than one complex query.