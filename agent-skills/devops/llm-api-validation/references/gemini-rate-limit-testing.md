# Gemini Free Tier Rate-Limit Testing Methodology

Tested Aug 10, 2026 at 01:20 CDT by Altair.

## Quick Test Script

```python
import requests, time

MODEL = 'gemini-2.5-flash'  # or gemini-3.5-flash, gemini-3.6-flash
KEY = 'your_key_here'
URL = f'https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={KEY}'

success = 0
start = time.time()

for i in range(60):
    r = requests.post(URL, json={'contents':[{'parts':[{'text':'hi'}]}]}, timeout=10)
    if r.status_code == 200:
        success += 1
    elif r.status_code == 429:
        print(f'RATE LIMITED after {success} successes')
        break
    elif r.status_code == 503:
        print(f'OVERLOADED (503) after {success} successes')
        break
    else:
        print(f'ERROR {r.status_code}: {r.text[:100]}')
        break
    time.sleep(1.5)  # Stagger to avoid burst triggering

elapsed = time.time() - start
rpm = (success / elapsed) * 60
print(f'Results: {success} successes in {elapsed:.1f}s = {rpm:.1f} RPM')
```

## Results (Aug 10, 2026)

| Model | Burst Limit | Limiter Type | Sustainable RPM | Notes |
|-------|------------|-------------|-----------------|-------|
| gemini-2.5-flash | 6 requests | 429 rate limit | ~10 RPM | Most consistent |
| gemini-3.6-flash | 7 requests | 429 rate limit | ~7-10 RPM | Similar to 2.5 |
| gemini-3.5-flash | 15+ requests | 503 overload | ~10-15 RPM | Most generous quota but busiest model |

## Key Findings

1. **Limits are per-model** — Using one model does NOT consume another's quota. Confirmed by exhausting 2.5 and 3.6, then still getting 15 successes on 3.5.
2. **Combined throughput** — Rotating all 3 models yields ~22-28 RPM on free tier.
3. **3.5 Flash has best quota** but hits 503 (capacity) not 429 (rate limit) — it's oversubscribed.
4. **Think token overhead** — 3.5 Flash generates ~172 thinking tokens even for trivial "hi" prompts. Real prompts will have 2-10x token overhead.
5. **Stagger testing** — If you fire too fast, you'll hit burst limits not sustainable limits. Use >= 1.5s delay between requests to measure true RPM.

## Production Strategy

```
MODELS = ["gemini-3.5-flash", "gemini-2.5-flash", "gemini-3.6-flash"]
# Rotate in order: 3.5 first (best quota), fall back to 2.5/3.6 when 503 hits
```
