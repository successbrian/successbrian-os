# Firefox Cloudflare Breakthrough — Sep 17, 2026

## Problem
All 8 Firefox scrapers (`msv-firefox@1..8`) hitting **100% Cloudflare blocks** despite proxy router assigning 6 to Node Zero. Chromium workers (same proxy) were fine.

## Root Cause Analysis
1. **Wrong binary:** Firefox scraper was running `msv_scraper_firefox.py` (v3 copy) but missing v3's browser/context rotation
2. **Wrong proxy assignment:** `proxy_router.py` had only `msv-firefox@1` and `@2` on Zero; 3-8 on Alpha (direct)
3. **Insufficient delays:** Base 2-4.5s vs Cloudflare rate limits
4. **No browser recycling:** Single browser instance ran indefinitely

## Fixes Applied (Single Session)

### 1. Proxy Assignment Fix
**File:** `/home/successbrian/.hermes/profiles/altair/skills/devops/msv-scraper-optimization/scripts/proxy_router.py`

```python
# Before: Only 2 firefox on Zero
"msv-firefox@1": "alpha", "msv-firefox@2": "alpha",

# After: All 8 on Zero
"msv-firefox@1": "zero", "msv-firefox@2": "zero",
"msv-firefox@3": "zero", "msv-firefox@4": "zero",
"msv-firefox@5": "zero", "msv-firefox@6": "zero",
"msv-firefox@7": "zero", "msv-firefox@8": "zero",
```

### 2. Delay Tuning (2x-3x longer)
**File:** `/home/people_enricher/scrapers/msv/msv_scraper_v3.py` (copied to firefox)

```python
# Before
BASE_DELAY_MIN = 2.0
BASE_DELAY_MAX = 4.5
MODERATE_DELAY_MIN = 4.5
MODERATE_DELAY_MAX = 8.0
LONG_DELAY_MIN = 8.0
LONG_DELAY_MAX = 12.0

# After  
BASE_DELAY_MIN = 4.0
BASE_DELAY_MAX = 8.0
MODERATE_DELAY_MIN = 8.0
MODERATE_DELAY_MAX = 15.0
LONG_DELAY_MIN = 15.0
LONG_DELAY_MAX = 30.0
```

### 3. Browser/Context Rotation
```python
MAX_CONTEXTS_PER_BROWSER = 20     # was 50
BROWSER_RESTART_ON_ERRORS = 2     # was 3
CONSECUTIVE_ZERO_RECYCLE = 2      # NEW: recycle after 2 zero-progress cycles
```

### 4. Architecture Alignment
Copied `msv_scraper_v3.py` (Chromium) → `msv_scraper_firefox.py` so Firefox uses:
- Per-task DB connections
- Fresh context per request (`MAX_PAGES_PER_CONTEXT=1`)
- Adaptive Cloudflare detection ("Just a moment" wait 10s)
- Graceful degradation (skip task, restart browser on repeated errors)

## Verification Results (Sep 17 20:58)
- **All 8 scrapers: 0 blocks** across 3 consecutive cycles
- **Processing:** 8, 2, 3 records/cycle per scraper
- **Spotcheck:** HEALTHY — 1,236 persons/hr, 123 emails/hr, 681 relatives/hr
- **Daily tracker:** 79.4% (23,816/30,000 goal)
- **Proxy active:** "🌐 Using proxy: socks5://100.118.196.66:1080"

## Key Insight
Firefox is **more susceptible to Cloudflare** (71% block rate vs Chromium's 10%). The v3 architecture (browser rotation, context isolation, adaptive delays) works — but Firefox needs *more aggressive* parameters than Chromium because its fingerprint is more distinctive.

## Files Changed
1. `/home/successbrian/.hermes/profiles/altair/skills/devops/msv-scraper-optimization/scripts/proxy_router.py` — all 8 firefox → zero
2. `/home/people_enricher/scrapers/msv/msv_scraper_v3.py` — delay constants, rotation constants
3. `/home/people_enricher/scrapers/msv/msv_scraper_firefox.py` — copied from v3
4. Systemd services restarted: `msv-firefox@1..8`

## Monitoring
- `msv_spotcheck.sh` — writes-based health (emails, relatives, new_people)
- `msv_metrics_tracker.sh` — daily goal % (people.people.msv_date)
- Journalctl: `processed=N, blocks=0` per cycle = success