# 13:30 CDT — :30 Past the Hour Ecosystem Analysis

## Systems Checked

### DealsDesk
- **public.successbrian_outbox**: 1 msg/24h (Aug 29 13:33) — daily summary only, NOT real volume
- **sbos outbox**: 53 msgs/24h, last at 13:30 — actively reporting
- **marketplace_listings**: 498 entries/24h, last write 12:07 today
  - Sources: craigslist (192), ebay_typo_sniper (126), jawa.gg (94), eBay Browse API (39), ebay (32)
  - STEAL: 29, SNATCH: 24 → 53 quality deals today
- **deal_api.py**: PID 46843, running as orphan process (no systemd unit, `systemctl is-active deal-api` = inactive)
- **dealsdesk-agent.service**: active (systemd)

### Meghan-alpha
- Two processes running simultaneously:
  - PID 35405: meghan_alpha_kilocode.py (started 10:08)
  - PID 45857: meghan_alpha.py (started Aug 28)
- public.outbox: 8,261 msgs/24h, last msg 13:30:58
- sbos outbox: 0 msgs (meghan writes to public.outbox, not sbos schema)

### successbrian-svc
- Active (PID 46429, systemd), running since Aug 27 21:57
- 15 msgs delivered in last hour
- Redis queue: 0 (healthy, draining)
- Journal shows real-time meghan-alpha message delivery (msg_id 125202–125220 at 13:30–13:34)

### AnythingLLM
- Port 3000: `{"online":true}` (confirmed) — node process PID 34592
- Port 8080: `{"detail":"Not Found"}` — NOT AnythingLLM (FastAPI service from something else)
- Port 3001: 000 (connection refused)

### Resources
- Disk: 82% used (317G free on 1.8T) — warning level
- Memory: 14G/90G used, 75G available — healthy
- Load: 37.71/16 cores — driven by single llama-server at 276% CPU (DealsDesk inference, legitimate)

## Fix Applied

**pg_to_redis_outbox_bridge.py was DEAD** — the background process that bridges `public.successbrian_outbox` → Redis had died. This caused:
- 390 messages accumulated with `telegram_message_id IS NULL` (growing at 120/hr)
- Redis queue appeared healthy (stuck at 0) because the primary bridge (`pg_outbox_bridge.py`) was still feeding from `successbrian_os.agent_outbox`
- The failure was INVISIBLE from standard triage (Redis LLEN=0, sbos outbox active)

**Recovery**:
1. Started pg_to_redis_outbox_bridge.py as background process (PID 36110)
2. Created `/etc/systemd/system/pg-to-redis-outbox-bridge.service` with `Restart=always` + enabled at boot
3. Killed background process, confirmed single systemd-managed instance (PID 40617)
4. Verified: Redis queue draining, "Redis connection OK" logged, backlog clearing

## Questions Pushed (priority=3)

1. **Dual meghan-alpha processes** (PID 35405 kilocode + PID 45857 standard) both running, both writing to same outbox. Consolidate to one?
2. **deal-api.py orphan process** (PID 46843, no systemd unit). Create deal-api.service with auto-restart?

## Key Learning

The two outbox tables (`public.successbrian_outbox` and `successbrian_os.agent_outbox`) use DIFFERENT schemas and DIFFERENT bridge processes. A dead pg_to_redis bridge is invisible when the sbos-schema bridge is still working. Direct table queries on `public.successbrian_outbox WHERE telegram_message_id IS NULL` are the only reliable detection method.