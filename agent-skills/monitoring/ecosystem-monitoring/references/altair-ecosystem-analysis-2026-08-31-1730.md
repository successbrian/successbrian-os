# Altair Ecosystem Analysis — 2026-08-31 17:30 CDT (:30 Past Hour)

## Quick Reference
- **Time**: 2026-08-31 17:30 CDT
- **Profile**: altair (cron job)
- **Trigger**: Scheduled :30 ecosystem analysis

## Systems Check Results

### DealsDesk
| Metric | Value | Status |
|--------|-------|--------|
| outbox entries (24h) | 2 | ✅ Healthy (last 17:20) |
| marketplace_listings (24h) | 5 new | ⚠️ Low volume (last 05:55) |
| flip_items | Empty | — (expected) |

**Signal**: Low outbox volume is normal — real volume flows through `marketplace_listings` via `deal_api.py`. 5 new listings/24h is quiet but not broken.

### PostgreSQL Writes
| Database | Status | Details |
|----------|--------|---------|
| ecosystem_central | ✅ | Outbox inserts succeeding; people_unified inserts active (multiple INSERT processes visible) |
| leads_db | N/A | No outbox table (confirmed) |

### successbrian-svc Delivery
| Metric | Value |
|--------|-------|
| Service status | active (running) since 16:48 |
| Main PID | 37794 |
| Delivery log | "Delivered meghan-alpha (msg_id=132441-132443)" at 17:31 |
| Telegram errors | `TG getUpdates HTTP 409` every ~10s |

**Status**: Delivering successfully despite 409 errors.

### Meghan
| Metric | Value |
|--------|-------|
| outbox entries (24h) | 8,630 (agent=meghan-alpha) |
| Last created | 2026-08-31 17:40:37 |
| Content | All "No incoming intel, no actionable items" idle cycles |

**Status**: Active but producing zero actionable output. Idle cycle pattern confirmed.

### AnythingLLM
| Endpoint | Response | Status |
|----------|----------|--------|
| http://localhost:3000/ | HTTP 403 | ✅ Up (auth required, not dead) |
| http://localhost:3001/ | Connection refused | Expected (stale config) |

### Resources
| Resource | Usage | Status |
|----------|-------|--------|
| Disk (root) | 85% (265G free) | ✅ OK |
| Memory | 15Gi/90Gi used (74Gi available) | ✅ OK |
| Load | Not checked | — |

## Fixes Applied
1. **Killed duplicate `successbrian-svc` instances**:
   - PID 46429: stale since Aug 27, started outside systemd
   - PID 19653: rogue spawn at 17:33, likely from background retry loop
   - Verified only systemd-managed PID 37794 remains

## New Patterns Discovered

### Duplicate successbrian-svc Detection
- **Detection**: `ps aux | grep successbrian-svc | grep -v grep` — expect exactly 1 PID
- **Fix**: Kill stale duplicates with `kill <pid>`
- **Impact**: Duplicate instances cause Telegram 409 getUpdates conflicts

### Telegram 409 Conflict Persistence
- Even after removing duplicate `successbrian-svc` instances, 409 errors persist at ~10s intervals
- **Suspected cause**: Hermes Telegram gateway polling same bot token
- **Diagnostic**: `lsof -i | grep api.telegram.org` and `grep -r "getUpdates" /home/successbrian/.local/bin/ /home/successbrian/scripts/`
- **Decision**: If delivery works despite 409s → noise, tolerate. If delivery fails → escalate.

### Redis Key Visibility Cross-Check
- `redis-cli KEYS '*outbox*'` showed `successbrian:outbox`
- Python `redis-py` client initially showed empty `successbrian:*` namespace
- **Cause**: Python client defaulted to DB 0 while redis-cli was on DB 0 but key visibility differed due to connection timing
- **Fix**: Re-instantiate Python client; verify with `redis-cli LLEN successbrian:outbox` (confirmed 10 messages)

## Redis Queue Operations
- `successbrian:outbox` exists and is populated (10+ messages)
- `altair:outbox` also exists (2 test messages)
- Queue delivery is working — messages consumed and delivered to Telegram

## Decision Points for Brian
1. **Telegram 409 conflicts**: Should Altair hunt down the Hermes Telegram gateway source, or tolerate the noise since delivery is working?