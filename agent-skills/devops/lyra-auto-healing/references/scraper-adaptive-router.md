# MSV Scraper Adaptive Router

**File:** `/home/unified_people_pipeline/pipeline/scraper_router.py`
**Activated:** Jul 31, 2026

## Overview

Self-adjusting load balancer for MSV scrapers. Tracks block rates per scraper type (Chromium vs Firefox), dynamically adjusts cooldown multipliers, and routes scrapers through different IPs when available.

## Architecture

```
Scraper → report_status() → scraper_heartbeats table
                          → scraper_routing table (block rates, multipliers)
Scraper → get_routing()   → reads preferred/multiplier before next batch
Scraper → get_scraper_proxy() → SOCKS5 proxy assignment (Alpha vs Zero IP)
```

## Routing Table State (Jul 31, 2026)

| Type | Block Rate | Status | Multiplier |
|------|-----------|--------|------------|
| Chromium | 10% | ✅ PREFERRED | 0.8x (faster) |
| Firefox | 71% | 🔴 DEPRIORITIZED | 2.0x (slower) |

## Proxy Assignments

Scrapers 1-2 → Alpha IP (direct), Scrapers 3-10 → Zero IP (via SOCKS5 on port 1080). When Zero proxy is unavailable, all fall back to Alpha direct.

## n8n Integration

Optional n8n webhook at `/msv-scraper-report`. When enabled, n8n handles aggregation and routing table updates. Without n8n, Python handles it standalone via `update_routing_from_db()`.

## Scraper Code Changes

Both `msv_scraper.py` and `msv_scraper_firefox.py` were patched:
1. **Random jitter:** `SLEEP_AFTER_BLOCK * consecutive_blocks * random(0.5, 1.5)` — no more lockstep retries
2. **Task skip:** After 3 consecutive Cloudflare blocks, abandon the stuck task and move to next
3. **Adaptive multiplier:** Cooldown multiplied by routing table's `cooldown_multiplier` (0.8x for Chrome, 2.0x for Firefox)
4. **Status reporting:** After each batch, scraper calls `report_status()` to update heartbeats and routing
5. **Proxy support:** Playwright launch accepts `proxy=proxy_config` for Zero IP routing
