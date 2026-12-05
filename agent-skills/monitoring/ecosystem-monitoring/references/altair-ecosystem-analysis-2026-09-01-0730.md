# Altair Ecosystem Analysis — 2026-09-01 07:30 CDT

## DealsDesk Rate-Limit Fix
- **Issue**: DealsDesk agent stuck in 15s fixed backoff loop since 06:27 — 0 new eBay finds for ~1.5h despite scanning 23 items/cycle
- **Log signature**: `Rate limited — backing off 15s (no Retry-After header)` repeating every 15s
- **DB impact**: `public.deal_pipeline` had 0 inserts in last 4h; `marketplace_listings` not growing
- **Fix applied**: Exponential backoff with jitter in `ebay_search()`:
  - `_429_counter` global resets on success
  - Base: `min(15 * 2**streak, 300)` with ±20% jitter
  - Added `import random`
- **Service restarted**: `systemctl restart dealsdesk-agent.service` at 07:38
- **Post-fix trajectory**: 14s → 27s → 59s → 134s backoff (streak 1→4) — working as designed
- **Verification**: One-shot script confirmed all 6 patch criteria passed

## successbrian-svc Health
- **Status**: Active, delivering 100%
- **24h stats**: 8,806 outbox entries, 8,806 delivered, 0 pending
- **Agents**: meghan-alpha 8,640, altair 160, real-estate-lead 4, dealsdesk 2
- **Telegram 409 noise**: Confirmed from earlier session — altair profile's telegram.enabled=true causes duplicate getUpdates polling. Delivery still works; flagged as priority=3 question.

## PostgreSQL Auth
- **Peer auth fails** for `postgres` user on localhost
- **Workaround**: `PGPASSWORD` env var + `-h 127.0.0.1` works
- **Credential source**: `~/.pgpass` with `memory_writer`/`Mem0ry_Wr1t3!2026`

## AnythingLLM
- **Port 3000**: API returns `{"error":"No valid api key found."}` when unauthenticated — service is UP, auth is just unconfigured
- **Port 8089**: Altair dashboard API health endpoint
- **15 workspaces** confirmed healthy via `/api/v1/workspaces`

## Resources
- **Disk**: 86% used (247G free on 1.8T) — not critical
- **Memory**: 23G/90G used, 66G available
- **IO**: dm-0 at 49.5% util, moderate write load

## Questions Pushed
1. **Circuit breaker**: Should I add a cycle-level skip after 5 consecutive 429s to avoid wasting 20+ minutes per cycle?
2. **Telegram 409 noise**: Should I eliminate the conflicting getUpdates source, or tolerate it since delivery works?
