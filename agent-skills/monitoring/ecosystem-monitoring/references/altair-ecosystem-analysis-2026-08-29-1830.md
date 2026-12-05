# Altair Ecosystem Analysis — 2026-08-29 18:30 CDT

## Context
:30 past the hour health check. User asked to verify DealsDesk eBay finds, PostgreSQL writes, successbrian-svc delivery, Meghan activity, AnythingLLM health, and resource usage.

## Database Schema Discovery
- `successbrian_outbox` table lives in `ecosystem_central.public` schema, NOT `leads_db`.
- Columns: `id, agent, message_text, urls, priority, telegram_message_id, telegram_chat_id, created_at`
- NO `sent_at` column — delivery tracked via `telegram_message_id` (NULL=unsent, non-NULL=delivered).
- Parallel table `successbrian_os.outbox` has DIFFERENT schema: `id, source_agent, message_type, target_agent, subject, body, priority, delivered_at, created_at`. Uses `source_agent` not `agent`, `body` not `message_text`.

## Metrics (18:30 CDT)

| System | Metric | Value |
|--------|--------|-------|
| DealsDesk outbox (24h) | messages | 2 (both delivered, telegram_message_id set) |
| marketplace_listings (today) | new records | 650 (as of 18:39) |
| marketplace_listings (24h) | new records | 909 |
| Active STEAL tier | listings | 46 |
| Active DEAL tier | listings | 6 |
| PostgreSQL outbox sent (24h) | messages | 8,734 |
| PostgreSQL outbox unsent (24h) | messages | 0 |
| meghan-alpha outbox (24h) | messages | 8,634 |
| successbrian-svc | status | active (PID 46429) |
| successbrian-svc last delivery | msg_id | 120970 @ 18:32:08 |
| deal_api.py | status | running (PID 46843, Aug 27) |
| AnythingLLM | port 3001 | `{"online":true}` (healthy) |
| AnythingLLM | port 3030 | 000 (not bound) |
| Disk | usage | 83% (302G free) |
| Memory | usage | 53/90 Gi (36Gi available) |
| Load average | 1/5/15min | 23.05 / 20.27 / 20.66 |
| A2A agents | active | 16/16 |

## Key Findings

### 1. Agent name: meghan-alpha (not meghan)
- `agent='meghan'` in public.successbrian_outbox: 0 records in 24h, last entry Aug 22 (cycle #51620)
- `agent='meghan-alpha'` in public.successbrian_outbox: 8,634 records in 24h, cycling every 60s (cycle ~53622)
- meghan-alpha cycles are active and delivered, but content is consistently "No incoming intel, no actionable items"

### 2. Meghan-alpha "no intel" pattern
Every recent cycle reports:
- "No incoming intel, no actionable items"
- "Memory backend: No new context retrieved"
- "Empty A2A message (P50, no sender, no content) logged as noise"

Since AnythingLLM responds OK on port 3001, the issue may be:
(a) Nothing being pushed to the intel buffer/AnythingLLM workspace — genuine quiet state
(b) Broken A2A message flow from sub-agents — empty P50 payloads received
(c) Memory write cadence (15-min) not syncing properly

### 3. AnythingLLM port transition
- SERVER_PORT='3001' in /home/successbrian/anything-llm/server/.env
- Port 3030 returns 000 (not bound). Was likely reconfigured from 3030 to 3001.
- DealsDesk pastes already reference http://127.0.0.1:3001 correctly.

### 4. Redis queue flow
- successbrian:outbox Redis queue receives messages from successbrian-svc daemon
- 5 pending meghan-alpha messages observed, then consumed/delivered by daemon
- Daemon (PID 46429) delivering in real-time

### 5. Disk warning
83% disk usage (302G free) — approaching warning threshold. Not critical but worth monitoring.

## Decisions Asked of Brian
1. Meghan-alpha "no intel" — investigate A2A flow or treat as quiet state? (Q3)
2. AnythingLLM RAG sync (intel_sync_manager.py) — wire it in or defer? (Q3)

## Commands Used
psql -d ecosystem_central -t -c "SELECT COUNT(*) FROM successbrian_outbox WHERE agent='dealsdesk' AND created_at >= NOW() - INTERVAL '24 hours';"
psql -d ecosystem_central -t -c "SELECT deal_tier, COUNT(*) FROM marketplace_listings WHERE status='active' GROUP BY deal_tier ORDER BY deal_tier;"
curl -s http://127.0.0.1:3001/api/ping  # -> {"online":true}
redis-cli -a 'RedisA2A2026SecurePass' llen successbrian:outbox
