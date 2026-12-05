# Sep 18 2026 :30 Cycle — Session Data

## Outbox State (05:15 CDT)
- Total outbox 24h: 114 records
- DealsDesk outbox 24h: 15 (5 dealsdesk-specific), last 04:00 today
- Meghan outbox 24h: 8, last 2026-09-17 20:00 (~9h stale)
- Telegram delivery: 114/114 (100%) — all have telegram_message_id
- Outbox queue (Redis): 0 (drained)

## System Metrics (05:15 CDT)
- Disk: 62% (1.8T total, 1.1T used, 673G avail)
- Memory: 25/90GB used, 2.4GB free, 79GB buff/cache
- Swap: 13/201GB
- Load avg: 25.69 (high but adequate resources)
- Uptime: 30 days

## Services Status (05:15 CDT)
| Service | Systemd | Process | Port | Verified |
|---------|---------|---------|------|----------|
| pgbouncer | masked/failed | PID 36919 (manual) | TCP 6432 | Yes (query works) |
| successbrian-svc | active | PID 31380 | — | Yes (11h uptime) |
| vera_enricher | active | PID 21330 (restarted 05:14) | — | Yes (cycle 0514, no pending tasks) |
| oliabo | inactive | none | — | DOWN |
| AnythingLLM | node 7161+7187 | active | 3000/8082 | Yes (UI + API) |
| Meghan | processor PID 3466 | running | — | Silent 9h |

## DB Verification
- Direct PG writes: OK (4+ INSERTs/sec on people_unified)
- pgbouncer TCP 6432: SELECT 1 verified
- ecosystem_central: connected directly (not via altair)
- DealsDesk data: ecosystem_central tables (deal_pipeline, deal_desk_intelligence)

## Fixes Attempted
- pgbouncer: Confirmed manual TCP instance working. Systemd mask cosmetic only. No fix applied (requires interactive auth to unmask).

## Decisions Pushed to Brian
1. Q1 Meghan: No outbox pushes since Sep 17 20:00 (~9h). Processor running PID 3466 but silent.
2. Q2 Oliabo: Service DOWN - no systemd unit, no process. Revenue pipeline dead 7+ days.

---

## Sep 18 2026 :30 Cycle (18:30 CDT)

- **Outbox**: 122 total/24h (100% delivered). DealsDesk: 16 (last 16:11). Meghan: 8 (last 06:30). Altair: 97 (last 17:33).
- **System**: Disk 62%, Mem 27GB used/64GB free, Load 28.82 (30d stable).
- **Services**: dealsdesk-agent running (systemd false negative). Meghan dual-process (processor PID 43530 restarted 18:30 + kilocode PID 56939).
- **DealsDesk Data**: deal_desk_flips: 1 rec (Aug 7). deal_desk_intelligence: last Aug 29. deals table: EMPTY. **deals_listings DOES NOT EXIST** — use deal_pipeline, deal_desk_intelligence, deal_desk_flips instead.
- **Decisions pushed**: Q1 Meghan silent 12h — expected? Q2 DealsDesk data location.

**Lessons**: systemd short-name `is-active` false negatives (verify via `list-units --state=running`). Meghan dual-process check both. deals_listings not valid ecosystem_central table.