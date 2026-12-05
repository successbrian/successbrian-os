# Ecosystem Analysis — 2026-09-01 01:30 CDT

## Systems Checked
| System | Status | Notes |
|--------|--------|-------|
| DealsDesk agent | 🟡 Running, stalled | 0 eBay finds for 4+ hours. Rate-limited loop with 15s backoff, no Retry-After header. Last find: Aug 31 17:20. `marketplace_listings` last write unknown — scraper may still be feeding. |
| Meghan-alpha | 🟢 Active | 360 entries/hr, 8,636 in 24h. All delivered to TG. |
| successbrian-svc | 🟢 Delivering | Recurring TG getUpdates HTTP 409 (non-critical — messages landing). |
| AnythingLLM | 🟡 Running, unauthenticated | Active on :3000, documents embedding into LanceDB, but REST API returns `{"error":"No valid api key found."}`. `.env` has NO `ANYTHINGLLM_API_KEY` set. |
| Redis | 🟢 PONG | |
| Disk | 🟡 86% | 250GB free on 1.8T. |
| Memory | 🟢 90GB total / 17GB used / 72GB available | |
| Swap | 🟢 180GB free | |

## AnythingLLM Port Discovery (corrected)
- **Port 3000** = AnythingLLM API (returns JSON for `/api/v1/*`, HTML for frontend routes, requires auth). NOT just a SPA.
- **Port 3001** = connection refused (stale config reference).
- **Port 8089** = Altair dashboard API health.
- **Port 8080** = FastAPI service (returns `{"detail":"Not Found"}` — NOT AnythingLLM).
- **Port 8888** = SearXNG.

## DealsDesk Rate-Limit Loop Pattern
- Log signature: `Rate limited — backing off 15s (no Retry-After header)` repeating every 15s
- Agent scan output: `New: 0 | Total hits: 0 | Scanned: 23`
- `dealsdesk-agent.service` active since Aug 31 21:38 (3h 53min at time of check)
- `deals-api.service` running separately on port 5050 — may still be feeding `marketplace_listings`
- **Key distinction**: Agent gateway rate-limited ≠ scraper dead. Check `marketplace_listings` for recent eBay entries before declaring full stall.

## successbrian-svc Telegram 409 Noise
- Persistent `TG getUpdates HTTP 409` every ~10s in logs
- Delivery still working (msg_ids 134398-134403 sent successfully)
- Root cause: altair profile has `telegram.enabled: true` — its gateway polls same bot token
- **Non-critical if delivery succeeds** — only fix if `Send failed` appears in logs

## Questions Pushed to Brian
1. DealsDesk: Restart agent to clear stale state, or is this eBay blocking requiring proxy/headers/query change?
2. AnythingLLM: Generate new API key for REST access, or is local-only usage sufficient?
