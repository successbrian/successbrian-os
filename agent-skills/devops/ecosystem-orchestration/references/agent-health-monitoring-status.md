# Agent Health Monitoring — Current State (Task 20 Assessment)

**Assessed:** 2026-07-18 by Altair (VP Infrastructure / Chief Opportunity Scout)

## Summary
Agent health monitoring infrastructure is **~60% complete**. Core orchestration exists but three critical Task 20 requirements are missing.

## What Exists (Working)
| Component | Location | Status |
|-----------|----------|--------|
| `status_master.py` | `~/.hermes/profiles/altair/scripts/` | Orchestrates 14+ per-agent status scripts |
| `agent_status.py` | `~/.hermes/profiles/altair/scripts/` | Shared writer → `altair.agent_daily_status` table |
| Per-agent status scripts | `status_altair.py`, `status_lyra.py`, `status_dealsdesk.py`, `status_meghan.py`, `status_oliabo.py`, `status_real_estate.py`, `status_blog_specialist.py`, etc. | All present, write daily check-ins |
| `altair.agent_daily_status` table | `llm_trainer` database | 9 target agents + others reporting (latest 2026-07-16) |
| `lyra_watchdog.py` | `~/.hermes/profiles/altair/scripts/` | Auto-heals 58 services via `systemctl restart` |
| `cron_heartbeat_watchdog.py` | `~/.hermes/profiles/altair/scripts/` | Runs via **system crontab** (crontab** (immune to Hermes scheduler freezes) |
| `successbrian-svc` | `~/.local/bin/successbrian-svc` | Redis→Telegram bridge exists, service **inactive** |

## The 9 Target Agents (Task 20)
| Agent | Profile Exists | systemd Service | Latest Status (2026-07-16) | Deployed |
|-------|---------------|-----------------|---------------------------|----------|
| altair | ✅ | ❌ | healthy | ✅ |
| lyra | ✅ | ❌ (own watchdog) | healthy (22 active, 10 failed) | ✅ |
| oliabo-lead | ✅ | ✅ `hermes-gateway-oliabo-lead.service` | degraded (0 tasks) | ✅ |
| real-estate-lead | ✅ | ❌ | degraded (0 cycles) | ✅ |
| meghan-gamma | ❌ (meghan profile) | ❌ | N/A | ❓ |
| meghan-assist-1 | ❌ | ❌ | N/A | ❓ |
| meghan-assist-2 | ❌ | ❌ | N/A | ❓ |
| dealsdesk | ✅ | ❌ | healthy (8 completed) | ✅ |
| blog-specialist | ✅ | ❌ | degraded (0 cycles) | ❌ **NOT DEPLOYED** |

## Missing (Task 20 Requirements)
1. **Heartbeat Telegram alerts** — No script reads `agent_daily_status` and pushes to `successbrian:outbox`
2. **Stalled detection (>24h no status)** — No query logic for `report_date < CURRENT_DATE - 1`
3. **Auto-restart via systemd** — Only `oliabo-lead` has service; Lyra watchdog only manages Lyra's 58 services

## Blocker: systemd Services Missing for 8/9 Agents
Only `hermes-gateway-oliabo-lead.service` is active. Need service files for:
- altair, lyra, real-estate-lead, meghan-gamma, meghan-assist-1, meghan-assist-2, dealsdesk, blog-specialist

## Blocker: successbrian-svc Not Running
Service is `inactive (dead)` — messages queue in Redis but never reach Telegram. Fix:
```bash
systemctl --user enable --now successbrian-svc.service
# or
nohup ~/.local/bin/successbrian-svc > /tmp/successbrian-svc.log 2>&1 &
```

## Recommended Next Steps
1. Create systemd service files for 8 missing agents (reference: `hermes-gateway-oliabo-lead.service`)
2. Deploy blog-specialist (Task 11/14)
3. Enable `successbrian-svc` as systemd service
4. Build `health_monitor.py`:
   - Query `altair.agent_daily_status` for agents with `report_date < CURRENT_DATE - 1`
   - Push alert JSON to Redis `successbrian:outbox`
   - Map agent → systemd service name → `systemctl restart`
5. Schedule `health_monitor.py` via system crontab every 30 min (like `cron_heartbeat_watchdog.py`)

## Related Files
- `scripts/cron_heartbeat_watchdog.py` — pattern for independent system crontab monitor
- `scripts/lyra_watchdog.py` — pattern for systemctl-based auto-restart
- `references/telegram-delivery-service.md` — successbrian-svc details
- `references/cron-heartbeat-watchdog.md` — external watchdog architecture