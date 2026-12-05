# Altair Ecosystem Analysis — 2026-08-31 12:30 CDT (:30 Past Hour)

## Quick Reference
- **Time**: 2026-08-31 12:30 CDT
- **Profile**: altair (cron job)
- **Trigger**: Scheduled :30 ecosystem analysis

## Systems Check Results

### DealsDesk
| Metric | Value | Status |
|--------|-------|--------|
| marketplace_listings (24h) | 218 new | ✅ Healthy |
| typo sniper source (24h) | 9 new | ✅ Healthy |
| deal_tier distribution | STEAL: 23, SNATCH: 6, GOOD_DEAL: 20, GREAT_DEAL: 13, EXCELLENT_DEAL: 12, MARGINAL: 43, DROPPED: 97, DEAL: 2, REJECTED: 2 | — |
| High-tier active (STEAL+SNATCH) | 29 | ⚠️ Stuck in DB |
| outbox entries (24h) | 1 | ⚠️ Degraded |
| outbox entries (7d) | 88 | ⚠️ Low |
| snipe alerts sent (24h) | 0 | ❌ Broken |

**Root cause**: `dl360_snipe_alerts.py` hitting eBay API 429 on last 2 cron runs (06:00 + 12:00). Log shows repeated "HTTP 429 rate limited, backing off 5s/10s/20s (attempt 1/3/3) — Exhausted retries after 429 rate limiting". 0 alerts sent.

### PostgreSQL Writes
| Database | Status | Details |
|----------|--------|---------|
| ecosystem_central | ✅ | marketplace_listings: 218 inserts/24h, successbrian_outbox: 8,888 inserts/24h |
| leads_db | N/A | No outbox table (confirmed) |
| people_unified | ✅ | 268 GB (largest) |

### successbrian-svc Delivery
| Metric | Value |
|--------|-------|
| Total outbox (24h) | 8,888 |
| Undelivered (telegram_message_id IS NULL) | 0 |
| Last delivery | 2026-08-31 11:31:22 |

**Status**: Fully healthy — all messages delivered.

### Meghan
| Metric | Value |
|--------|-------|
| Cycles (24h) | 8,770 |
| Latest cycle | #59539 at 11:31:04 |
| Content | All "nominal / no incoming intel" |
| Cycle mismatch | Reports #59539, system shows #56 (self-flagged) |

**Status**: Cycling nominally but producing zero actionable output. Cosmetic cycle number mismatch.

### AnythingLLM
| Endpoint | Response |
|----------|----------|
| http://localhost:3000/api/health | HTTP 200, 147ms |

**Status**: Healthy on port 3000.

### Resources
| Resource | Usage | Status |
|----------|-------|--------|
| Disk (root) | 84% (283G free) | ✅ OK |
| Memory | 26Gi/90Gi used (63Gi available) | ✅ OK |
| Load | Not checked | — |

## Fixes Applied
1. **Pushed analysis to Redis queue** (priority=1) — signal-level summary delivered to Brian via Telegram
2. **Pushed Question 1** (priority=3): DealsDesk snipe fix direction — query local DB for high-tier deals vs add exponential backoff to eBay calls
3. **Pushed Question 2** (priority=3): Meghan cycle mismatch — investigate or ignore?

## New Patterns Discovered

### DealsDesk Snipe Pipeline Rate-Limit Pattern
- **Script**: `/home/successbrian/.hermes/profiles/dealsdesk/scripts/dl360_snipe_alerts.py`
- **Schedule**: `0 */6 * * *` (every 6 hours)
- **Failure mode**: eBay API returns 429, script retries 3x with 5s/10s/20s backoff, then exhausts and exits with 0 alerts
- **Impact**: 29 high-tier deals (STEAL/SNATCH) accumulate in `marketplace_listings` but never reach Telegram
- **Workaround option**: Query `marketplace_listings` locally for `deal_tier IN ('STEAL','SNATCH') AND status='active' AND archived=false` instead of hitting eBay API
- **Escalation needed**: Brian decision on architecture fix

### Meghan Cycle Number Mismatch
- **Reported**: Cycle #59539
- **System context**: Run cycle #56
- **Meghan self-flagged**: "discrepancy noted"
- **Impact**: Likely cosmetic display bug, but could indicate sync issue with AnythingLLM memory writes
- **Frequency**: Every cycle reports the mismatch

## Redis Queue Operations
```python
import redis, json
r = redis.Redis(host='127.0.0.1', password='RedisA2A2026SecurePass', decode_responses=True)
r.lpush('successbrian:outbox', json.dumps({
    'from': 'altair',
    'text': '...',
    'priority': N,
    'urls': []
}))
```
- Queue length before: 10 messages (all Meghan)
- After analysis push: 11
- After Q1 push: 12
- After Q2 push: 13
- Format verified working

## Decision Points for Brian
1. **Snipe pipeline**: Patch to query local DB (avoids eBay rate limits entirely) vs extend backoff/retry logic
2. **Meghan cycle mismatch**: Debug the counter sync or mark as known cosmetic issue

## Files to Check Next Session
- `/home/successbrian/.hermes/profiles/dealsdesk/scripts/dl360_snipe_alerts.py` — for rate-limit handling
- `ecosystem_central.public.marketplace_listings` — verify STEAL/SNATCH count growing
- Meghan's cycle counter logic (where is run cycle #56 coming from?)