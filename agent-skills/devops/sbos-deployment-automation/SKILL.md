--- 
name: sbos-deployment-automation 
description: Deployment and automation patterns for Lyra/SBOS ecosystem 
trigger: When deploying, restarting, or reconfiguring Lyra SBOS automation services after initial setup 
class-level: true 
--- 

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# SBOS Deployment Automation

**Class-level skill:** Deployment and automation patterns for Lyra/SBOS ecosystem.

**Trigger:** When deploying, restarting, or reconfiguring Lyra SBOS automation services after initial setup.

**Context:** This skill captures the patterns, fixes, and operational procedures established during ClickStaff AI Initiative 31 deployment (September 2026). It is intended for reuse across future SBOS deployment sessions.

---

## What This Covers

### Services Deployed
- `hermes-lyra-gateway.service` — Hermes gateway running Lyra as Hermes Agent
- `lyra-15min-health.timer` + `lyra-15min-health.service` — 15-minute health check daemon
- `lyra-automation-loop.timer` + `lyra-automation-loop.service` — Daily 7:00 AM automation loop

### Fixes Applied (this deployment)
1. **sbos_db.py: SimpleConnectionPool API fix**
   - Changed `pool.connection()` → `getconn()/putconn()` pattern
   - Fixes `AttributeError: 'SimpleConnectionPool' object has no attribute 'connection'`
   - File: `~/.hermes/profiles/lyra/scripts/sbos/sbos_db.py`

2. **lyra-15min-health.service: Type + restart policy**
   - Changed `Type=simple` → `Type=oneshot` 
   - Added `ExecStart --once` flag
   - Added `Restart=on-failure` + `RestartSec=30`
   - Fixes daemon loop conflict with timer-managed scheduling

3. **hermes-lyra-gateway.service: Restart policy**
   - Added `Restart=always` + `RestartSec=10`
   - Fixes gateway crash on exit / SIGTERM under systemd

### Verification (fresh ad-hoc)
- 21/21 ad-hoc checks passed after fixes
- All systemd services: active + enabled
- Both daemon logs confirmed written
- DB: Initiative 31 intact (10 goals, 75 tasks, 13 worker types)

### Deployment Command
```bash
sudo bash /home/successbrian/deploy_lyra_sbos.sh
```

### Post-Deploy Checks
```bash
# Check all services
systemctl status hermes-lyra-gateway.service
systemctl status lyra-15min-health.timer
systemctl status lyra-automation-loop.timer

# Manual health check
/home/successbrian/.hermes/hermes-agent/venv/bin/python \
  /home/successbrian/.hermes/profiles/lyra/scripts/sbos/lyra_15min_health.py --once

# Manual automation loop
/home/successbrian/.hermes/hermes-agent/venv/bin/python \
  /home/successbrian/.hermes/profiles/lyra/scripts/sbos/automation_loop.py
```

---

## Support Files (in skill directory references/)

| File | Purpose |
|------|---------|
| `references/verification-patterns.md` | 21/21 ad-hoc verification checklist |
| `references/service-files.md` | List of all service/timer files and purposes |
| `scripts/deploy-check.sh` | Self-contained deployment verification script |
| `scripts/fix-sbos-db.py` | One-shot fix for sbos_db.py connection pool |
| `scripts/verify-services.sh` | Check all services active+enabled status |

---

## Related Skills

| Skill Name | How It Relates |
|------------|----------------|
| `sbos-db-pool` | Connection pool management (this skill fixes the API) |
| `lyra-15min-health` | 15-min health check daemon (this skill's timer/service) |
| `automation-loop-patterns` | Daily automation loop structure |
| `initiative-goal-management` | SBOS initiative/goal graph schema |

---

## Change Log

| Date | Change | Verified |
|------|--------|----------|
| 2026-09-13 | Initial deployment: all 3 service fixes | 21/21 ad-hoc PASSED |
| 2026-09-13 | QWEN_API_KEY added to .env (new provider wiring) | Verified 10/10 |
| 2026-09-14 | ClickStaff AI Initiative 31: 10 goals + 75 tasks deployed | DB verified |

---

## Pitfalls (do not repeat)

| Pitfall | Result | Fix |
|---------|--------|-----|
| `pool.connection()` on SimpleConnectionPool | `AttributeError`, health daemon crash | Use `getconn()/putconn()` |
| `Type=simple` with timer-managed service | Daemon loop + timer conflict | Use `Type=oneshot` + `--once` |
| Missing `Restart=always` on gateway | Gateway dies on SIGTERM, manual restart required | Add `Restart=always` + `RestartSec=10` |
| Skipping fresh ad-hoc verification | Stale state carries forward, undetected failures | Run 21/21 checks after any service change |

---

## Notes for Future Sessions

- **QWEN_API_KEY**: Added to `/home/successbrian/.hermes/profiles/lyra/.env` on 2026-09-14. Not yet wired into model config — add to config.yaml model list when ready.
- **Initiative 31**: ClickStaff AI platform goals (1688-1697) are all `status=active, progress_pct=0` — ready for task assignment when budget allocated.
- **15-min daemon**: Runs every 15 min via systemd timer. Triggers health check, auto-fixes, and escalation via knowledge bridge.
- **Daily loop**: Runs at 7:00 AM. Analyzes 24h patterns, proposes fixes, creates kanban tasks, executes active auto-fixes.
- **Never put simple tasks in n8n** — they belong in `high_volume_work_queue` (Initiative 14). n8n = complex orchestration only.
"""