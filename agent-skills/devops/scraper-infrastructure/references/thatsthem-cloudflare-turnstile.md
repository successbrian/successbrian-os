# That's Them — Cloudflare Turnstile Challenge (Jul 2026)

## The Problem

**That's Them (`thatsthem.com/name/{First-Last}`) now serves a Cloudflare Turnstile challenge page** instead of the JSON-LD person data.

### Symptoms
- `curl`/`urllib` returns ~80KB of minified JavaScript (New Relic + Turnstile widget)
- No JSON-LD `<script type="application/ld+json">` blocks in response
- Scraper logs "Found 0 person records" for every search
- Old Cloudflare detection checks for `['captcha', 'cf-browser', 'just a moment', 'js-challenge']` — **misses `turnstile`**

### Root Cause
Cloudflare upgraded from "I'm Under Attack" / JS challenge to **Turnstile** (invisible CAPTCHA). Turnstile requires:
1. JavaScript execution
2. Browser fingerprinting
3. Challenge-solving (automatic for real browsers, manual/automated for bots)

Simple HTTP clients (curl, urllib, requests, httpx) **cannot pass Turnstile**.

## Evidence (Jul 4, 2026)

```bash
# From Zero (100.118.196.66)
curl -sL 'https://thatsthem.com/name/John-Smith' | head -200
# Returns: New Relic loader + Turnstile widget + challenge form
# JSON-LD matches: 0
# Cloudflare patterns detected: turnstile: YES, challenge: YES
```

The scraper's detection:
```python
if any(x in html_lower for x in ['captcha', 'cf-browser', 'just a moment', 'js-challenge']):
    log("🚫 Blocked by Cloudflare!")
```
→ **Does not catch `turnstile`**, so it treats the challenge page as a "no results" page.

## Solution: Playwright with Stealth

**Only Playwright (or Selenium/Puppeteer) with a real browser context can pass Turnstile.**

### Required Setup
```bash
# On Zero (96GB RAM — can run 4-8 parallel contexts)
python3 -m playwright install chromium
python3 -m playwright install-deps chromium
pip install playwright-stealth  # critical for Turnstile bypass
```

### Scraper Architecture Change
| Component | Old (curl/urllib) | New (Playwright) |
|-----------|-------------------|------------------|
| Time/request | 2-3s | 15-30s |
| Success rate | 0% | 80-90% |
| Parallelism | 1 (sequential) | 4-8 contexts |
| Throughput | 0/hr | ~2,000-3,000/hr |

### Stealth Configuration
```python
from playwright.async_api import async_playwright
from playwright_stealth import stealth_async

async def fetch_thatsthem(page, name):
    url = f"https://thatsthem.com/name/{name.replace(' ', '-')}"
    await stealth_async(page)  # applies evasion scripts
    await page.goto(url, wait_until="networkidle", timeout=30000)
    # Wait for Turnstile to auto-solve (usually <5s on real browser)
    await page.wait_for_selector('script[type="application/ld+json"]', timeout=20000)
    content = await page.content()
    # Parse JSON-LD as before
```

### Parallelism on Zero
- Zero has 96GB RAM → supports 4-8 Chromium contexts simultaneously
- Target: 1 request per 5-10s per context = 6-12 req/min per worker
- 4 workers = 24-48 req/min = **1,440-2,880/hr**
- Use `--id` pattern: `thatsthem-pw-{1..4}` for log differentiation

## Impact on Existing Scrapers

| Scraper | Status | Action |
|---------|--------|--------|
| `/root/thatsthem_scraper.py` (Zero) | **BROKEN** — 0 results | Replace with Playwright version |
| `thatsthem_slow_scraper.py` (Alpha, 1 req/min) | **BROKEN** — same issue | Replace or retire |
| Other name-search sites (Spokeo, Whitepages, TruePeopleSearch) | **At risk** | Audit for Turnstile/Cloudflare upgrades |

## Detection Pattern for Future

Always check for Turnstile in Cloudflare detection:
```python
CLOUDFLARE_PATTERNS = [
    'captcha', 'cf-browser', 'just a moment', 'js-challenge',
    'turnstile', 'challenge-platform', 'cf-turnstile', 'turnstile-widget'
]
if any(x in html_lower for x in CLOUDFLARE_PATTERNS):
    log("🚫 Blocked by Cloudflare (Turnstile detected)")
    return None
```

## Related Files
- `references/thatsthem-person-merging-bug.md` — separate bug (merge all profiles into one person)
- `references/thatsthem-scraper-architecture.md` — cross-node architecture (Alpha slow vs Zero task-based)
- `references/thatsthem-slow-scraper.md` — curl-based 1 req/min pattern (now obsolete)