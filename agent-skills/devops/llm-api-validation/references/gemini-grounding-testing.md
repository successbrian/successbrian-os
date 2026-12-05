# Gemini Google Search Grounding — Free Tier Testing

**Test date:** August 10, 2026 ~02:00 CDT

## What Is Grounding?

Google Search grounding lets Gemini models query Google to answer questions requiring real-time or factual web knowledge. Enabled by passing `tools: [{'google_search': {}}]` in the API request. Free tier gets 5,000 search requests/month shared across ALL models.

## Test Results

### Availability Per Model

| Model | Grounding Works? | Notes |
|-------|-----------------|-------|
| gemini-2.5-flash | ✅ YES | Successfully searched web for dork queries and YouTube |
| gemini-3.5-flash | ⛔ Quota exhausted in test | Could not test — rate limited from prior usage |
| gemini-3.6-flash | ⛔ Quota exhausted in test | Could not test — rate limited from prior usage |

### Successful Grounding (2.5 Flash)

| Query Type | Prompt | Web Used? | Result |
|-----------|--------|-----------|--------|
| Google Dork | "Using Google dork syntax, find: site:github.com 'hermes-agent' stars:>100" | YES | Correctly structured dork, explained each operator |
| YouTube Search | "Find the most-watched YouTube video about Manacher's Algorithm. Who made it, how many views, what makes it good?" | YES | Found Tushar Roy's video (407K views) — REAL, verified result |
| Recent News | "What happened with the Google antitrust ruling in August 2026?" | NO | Model claimed it "can't access future events" despite it being Aug 2026 |

### Key Findings

1. **Grounding IS available on free tier** — No billing required. Works via `tools: [{'google_search': {}}]`.
2. **5,000 free searches/month** shared across ALL models. After 5,000: $14/1,000 searches.
3. **Grounding burns searches even if the model doesn't use the results** — the search request is made, then the model decides whether to incorporate it.
4. **News queries are unreliable** — Model may refuse to search for "future" events even in the current month.
5. **YouTube and dork queries work well** — Real, verifiable results returned.

## How to Test Grounding

```python
import requests

KEY = 'your_key'
MODEL = 'gemini-2.5-flash'  # Only one confirmed working on free tier
URL = f'https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={KEY}'

r = requests.post(URL, json={
    'contents': [{'parts': [{'text': 'What is the most popular Python library for ML in 2026?'}]}],
    'tools': [{'google_search': {}}]
}, timeout=30)

data = r.json()
grounding = data.get('candidates', [{}])[0].get('groundingMetadata', {})
chunks = grounding.get('groundingChunks', [])
web_used = len(chunks) > 0

print(f'Web search used: {web_used}')
print(f'Sources found: {len(chunks)}')
for chunk in chunks[:3]:
    print(f"  - {chunk.get('web', {}).get('title', '?')}: {chunk.get('web', {}).get('uri', '?')}")
```

## Quota Tracking

Built `gemini_quota.py` at `/home/successbrian/scripts/gemini_quota.py` with PG tables:
- `public.gemini_grounding_usage` — per-request logging (model, label, tokens, search_used)
- `public.gemini_quota_state` — monthly counter with auto-reset on 1st of month

Commands:
```bash
python3 ~/scripts/gemini_quota.py check          # View quota status
python3 ~/scripts/gemini_quota.py can-i-search   # Quick yes/no
python3 ~/scripts/gemini_quota.py log --model X --label Y   # Log usage
```

Cron job `gemini-quota-monitor` checks every 6 hours, alerts at 80/90/95%.

## Monthly Reset

- Resets on the **1st of each month** at midnight Pacific (2am CDT)
- Daily RPM limits reset at midnight Pacific every day
- The `gemini_quota.py` script auto-detects month boundaries and resets the counter
