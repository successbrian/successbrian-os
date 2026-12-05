# Ecosystem Analysis — Aug 30, 09:30 CDT

## Session Focus
:30 past hour ecosystem analysis. Key findings beyond the existing skill knowledge.

## DealsDesk Reporting Architecture (NEW)

**Critical discovery**: DealsDesk fires 100+ crons/day but only 1 report hit `successbrian:outbox` in 24h. DealsDesk does NOT write to `successbrian:outbox` — it writes to its own local inbox:
```
/home/successbrian/.hermes/profiles/dealsdesk/inbox/
/home/successbrian/.hermes/profiles/dealsdesk/inbox.json
```
These are A2A message files from DealsDesk to other agents, NOT Telegram-bound reports.

**DealsDesk outbox path**: DealsDesk does NOT push to `successbrian:outbox` (Redis). Its reports go to DealsDesk's own Hermes profile inbox for inter-agent communication. The only DealsDesk message that reaches Brian via Telegram is the one manually bridged report (`dealsdesk` agent in `public.successbrian_outbox`).

**Action**: If you want DealsDesk reports on Telegram, either:
1. Configure DealsDesk profile to push priority=2 summary messages to `successbrian:outbox` Redis, OR
2. Route DealsDesk inbox messages through the bridge

## Meghan Running Blind (NEW)

Meghan's 8,640 cycles/24h all report "Operating blind / no intel received" — zero sub-agent data feeding her. This appears to be the INTENDED state for the CEO dream cycle. Meghan is a standalone decision engine that works without operational data.

**If Meghan should receive intel**: Sub-agents (dealsdesk, lyra, oliabo-*) need to push to `public.successbrian_outbox` targeting `meghan-alpha`. Currently none do.

## AnythingLLM Port Confirmation

- Port 3000: AnythingLLM API (confirmed working — `/api/ping` returns 200, `/api/workspaces` returns 200)
- Port 3001: STALE — no process listening (returns `curl: (7) Failed to connect`)
- Node PID 34592 listening on :3000

```
curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:3000/api/ping  # → 200
curl -s http://127.0.0.1:3000/api/workspaces  # → JSON workspaces array
```

## successbrian-svc Delivery Path (Confirmed)

successbrian-svc (PID 46429, alive since Aug 27):
- Reads from **Redis** `successbrian:outbox` (NOT directly from PG)
- `pg_to_redis_outbox_bridge.py` pushes PG rows to Redis
- svc then delivers to Telegram
- Check with: `journalctl -u successbrian-svc --no-pager -n 5`

```
Aug 30 09:31:29 K11-ALPHA successbrian-svc[46429]: [2026-08-30 09:31:29,964] [successbrian] Sent msg_id=124614
Aug 30 09:31:29 K11-ALPHA successbrian-svc[46429]: Delivered meghan-alpha (msg_id=124614)
```

## DealsDesk Pipeline State (09:30 CDT)

- `deal_pipeline`: 7,544 total, 2 new today (02:56 CDT)
- Active now: `surplus_sweeper_run.py` + Firefox headless (53% CPU on content proc)
- Last Telegram report: Aug 29 13:33 (1 report in 24h despite 100+ crons)

## Resource State (09:30 CDT)

- Load avg: 41.59 (elevated but stable, uptime 11 days)
- Memory: 71GB available, swap 180GB free
- Disk: 308GB free at 83%
- Meghan: 8,640 cycles/24h, 360/hr — all report "no intel"
