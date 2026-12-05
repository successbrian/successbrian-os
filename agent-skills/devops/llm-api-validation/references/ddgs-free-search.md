# DDGS — Free Web Search for Vera's Gemini Tier 1

**Discovered:** August 10, 2026 during Gemini ecosystem build-out.

## What Is DDGS?

`ddgs` is the DuckDuckGo search Python library (renamed from `duckduckgo_search`). It provides free, anonymous web search with no API key, no quota, and no rate limits. Perfect for Tier 1 of the Gemini ecosystem: fetch web results → feed to Gemini as context → answer without burning grounding quota.

## Installation

```bash
pip install ddgs
```

Already installed on K11-Alpha (v8.1.1+).

## Quick Test

```python
from ddgs import DDGS

results = DDGS().text('weather minneapolis today', max_results=3)
for r in results:
    print(f"{r['title']}")
    print(f"  {r['href']}")
    print(f"  {r['body']}")
    print()
```

Returns real, current results. Confirmed working Aug 10 3am CDT — returned live NWS weather forecast for Aug 11, 2026.

## Use in Vera Worker

```python
from ddgs import DDGS

def search_web(query: str, max_results: int = 5) -> str:
    """Free web search results formatted as context for Gemini."""
    results = DDGS().text(query, max_results=max_results)
    if not results:
        return ""
    
    context = "Web search results:\n\n"
    for i, r in enumerate(results):
        context += f"{i+1}. {r['title']}\n   URL: {r['href']}\n   {r['body']}\n\n"
    return context

# Then in the worker:
# 1. Search web → context
# 2. Feed context + original prompt → Gemini (no grounding)
# 3. Return Gemini's answer
```

## Comparison

| Backend | API Key | Quota | Cost | Status |
|---------|---------|-------|------|--------|
| DDGS | None | Unlimited | Free | ✅ Working |
| SearXNG | None | Self-hosted | Free | 🔴 Broken (engines disabled) |
| Google Grounding | GEMINI_API_KEY | 5,000/month | Free | ✅ Working (2.5 Flash) |

DDGS is the immediate fallback while SearXNG remains broken.
