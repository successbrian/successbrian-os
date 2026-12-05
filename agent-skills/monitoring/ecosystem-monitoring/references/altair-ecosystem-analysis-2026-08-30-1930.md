# 19:30 CDT — :30 Past the Hour Ecosystem Analysis

## Systems Checked

### DealsDesk
- **successbrian_os.outbox** (Hermes inter-agent): 54 msgs/24h, latest 19:30:56 UTC ✓
- **public.successbrian_outbox** (svc daemon): N/A for dealsdesk
- **marketplace_listings**: 482 entries/24h, 0 in last 1h (scans on schedule)
- **deal_pipeline**: 1 entry/24h
- **deal_desk_issues_pending**: 3 total
- DB writes succeeding ✓

### Meghan-alpha (the REAL pipeline)
- **Actual running process**: PID 9714 (`/home/people_enricher/scripts/a2a-agent-bridge.py`), running 11 days, actively seeing A2A messages
- **Zombie processes**: PID 35405 (`meghan_alpha_kilocode.py`, started 10:08 today) and PID 45857 (`meghan_alpha.py`, started Aug 28) — both sleeping, 0 file descriptors, 0% CPU. NOT the active agent. Tried to kill — permission denied (root-owned).
- **intel_buffer** (decisions written here by meghan-alpha): 977 new/24h, latest 19:39:34 UTC
- **intel_buffer unacknowledged**: 4,598 backlog (net-decreasing: cron processes 10/5min = 2,880/day vs Meghan's 977/day generation)
- **public.successbrian_outbox** (svc outbox): 8,645 meghan-alpha messages/24h, ALL delivered to Telegram ✓
- **successbrian_os.outbox** (Hermes): 0 meghan messages (Meghan does NOT write here — routes through Redis + public.successbrian_outbox instead)
- **Cron bridge**: `meghan_intel_bridge.py` runs every 5min via system crontab (`/home/successbrian/scripts/meghan_intel_bridge.py`), log at `/home/successbrian/logs/meghan_intel_bridge.log`. Reads `intel_buffer` WHERE `source_agent='meghan-alpha' AND acknowledged=false`, pushes to `public.successbrian_outbox` + Redis `successbrian:outbox`, marks acknowledged=true.

### successbrian-svc
- Running (PID 46429, started Aug 27, 72h uptime) ✓
- 14 messages delivered in last hour
- Redis `successbrian:outbox` queue: 0 (being consumed immediately) ✓
- Journal confirms real-time meghan-alpha delivery (msg_id 127043–127059 at 19:30–19:31)

### AnythingLLM
- Port 3000: `{"online":true}` (node PID 34592) ✓
- Port 8080: `{"detail":"Not Found"}` — NOT AnythingLLM
- Port 3001: connection refused (stale config)

### Resources
- Disk: 82% used (326G free on 1.8T) — OK
- Memory: 15G/90G used, 74G available — healthy
- Load: 30.05/16 cores — driven by 30+ agent processes

## Fix Applied
None this session. The zombie Meghan processes (PID 35405, 45857) could not be killed — they are root-owned and the cron context lacks permissions. The real Meghan agent (PID 9714) is healthy.

## Questions Pushed (priority=3)

1. Hermes outbox has 115 pending messages (delivered_at=NULL) accumulating over 3 days — from lyra(93), dealsdesk(13), create_tasks(6), sbos-watcher(3). The successbrian-svc daemon handles a DIFFERENT outbox, so this backlog is in the Hermes messaging layer. Expected (broadcasts waiting for agent consumption) or investigate delivery mechanism?
2. Meghan's intel_buffer backlog is 4,598 unacknowledged decisions. Cron bridge processes 10/5min (2,880/day) vs Meghan's 977/day generation. Backlog is net-decreasing (~2.5 days to clear). Increase bridge frequency (1min/50batch)?

## Key Learning

**Meghan's full decision pipeline** (discovered Aug 30 2026):
1. `a2a-agent-bridge.py` (PID 9714) is the actual running Meghan agent — NOT `/root/meghan_alpha*.py` scripts
2. Decisions are written to `intel_buffer` table (columns: `id, source_agent, target_agent, content, category, title, priority, acknowledged, created_at`)
3. `meghan_intel_bridge.py` cron (every 5min) reads unacknowledged decisions, pushes to BOTH:
   - `public.successbrian_outbox` (PostgreSQL, for svc daemon persistence)
   - Redis `successbrian:outbox` (for immediate Telegram delivery)
4. `successbrian-svc` daemon consumes Redis → Telegram, records `telegram_message_id` in `public.successbrian_outbox`

**Pitfall: Three tables with "outbox" in the name** — when checking messaging health, you must check:
- `ecosystem_central.successbrian_os.outbox` (Hermes inter-agent, cols: source_agent/body/delivered_at)
- `ecosystem_central.public.successbrian_outbox` (svc daemon, cols: agent/message_text/telegram_message_id)
- Redis `successbrian:outbox` (in-memory queue between bridge and svc daemon)

**Pitfall: Meghan appears as a zombie but isn't dead** — `/root/meghan_alpha*.py` scripts can show as sleeping processes with 0 FDs. The real agent is `a2a-agent-bridge.py` managed by `a2a-agent-bridge.service`. Check `journalctl -u a2a-agent-bridge` for true health, not the Python process list.
