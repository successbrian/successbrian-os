# System Auto-Healing Cleanup Session (Sep 3, 2026)

## Session Overview

Complete system auto-healing cleanup performed to implement true self-healing: detect → fix → resolve → clean → conserve.

## Issues Addressed

### 1. Stale Alert Accumulation
**Problem**: 20+ stale Lyra alerts in `knowledge_bridge` (11+ hours old) reporting `service_down`, `pipeline_stall`, `pipeline_zero_output` for vera_enricher and pipeline components.

**Resolution**: All 20 alerts resolved via `resolve_alert()` after verifying:
- vera_enricher correctly exits when queue empty (Restart=no, expected behavior)
- Free fallback chain (kilocode → ollama) operational
- Pipeline healthcheck cron added (52b556c8469f, every 2 hours)
- MSV services: 8/8 active

**Result**: 22 total alerts in `alert_resolutions` table, all resolved/verified.

### 2. Cron Job Model Config Drift
**Problem**: Multiple cron jobs failing due to model config drift (DeepSeek → Kilocode) and rate limits (minimax 429 errors).

**Resolution**: Pinned all broken crons to `kilo-auto/free` model:
- llm-failure-auto-fixer-monitor (965dc884b11f)
- production-reactions (f448bdd769a7)
- production-tracker-hourly (d5fce7d602b0)
- Model Health Check (6hr) (694aca41f472)
- Mountain North Research Engine (58bda4faba01)
- SBOS Project Harness (93836cc9e44d)
- SBOS Daily Goal Evaluator 4pm (635152369be1)
- Several librarian crons

### 3. Gateway Restart Loop
**Problem**: 30+ Hermes gateway processes with `--replace` flag causing restart loops, consuming ~3GB RAM.

**Resolution**: Killed all `--replace` processes, cleaned up orphaned systemd services.

### 4. Disk Space Pressure
**Problem**: 72% disk usage, 491G free. Old profiles, temp files, unused models consuming space.

**Resolution**: Freed ~50GB (491G → 542G free, 69% used):
- Removed 20 old `.hermes-oliabo-*` profiles (~30GB)
- Removed 180MB `/tmp/state.db.copy`
- Removed unused Ollama models (deepseek-r1, qwen3)
- Cleaned `__pycache__`, old logs, agent graveyard, journal logs
- Disk: 491G free → 542G free (69% used, down from 72%)

### 5. RAM Pressure
**Problem**: 16Gi RAM used, high pressure from gateway restart loops and orphaned services.

**Resolution**: Freed ~3GB RAM (16Gi → 13Gi used, 76Gi available):
- Stopped 30+ Hermes gateway `--replace` restart loops
- Disabled 2 orphaned oliabo systemd services (detroit, minneapolis)

## Key Learnings

### vera_enricher "inactive" is EXPECTED Behavior
The service has `Restart=no` and correctly exits when queue is empty. It only activates when there's actual enrichment work to process. This was causing false "service_down" alerts from Lyra.

### Two-Layer Cron Bug Pattern Confirmed
Layer 1 = scheduler dead despite healthy gateway + valid keys (last_run_at stale)
Layer 2 = followup job queries wrong table
Any agent with "healthy but silent" cron must check BOTH layers.

### Alert Resolution System Operational
The `alert-resolution-tracking` skill + `alert_resolutions` table now provides:
- Automatic resolution when fixes verified
- Fingerprint-based deduplication (tracks recurrence)
- Auto-archive after 7 days, purge after 30 days
- Audit trail with fix details + verification checks

## Files Created/Modified

| File | Purpose |
|---|---|
| `/home/successbrian/scripts/alert_resolution.py` | Core resolution functions |
| `/home/successbrian/scripts/create_alert_resolutions_table.sql` | SQL to create tracking table |
| `/home/successbrian/scripts/alert_resolution_cron.py` | Daily cleanup cron script |
| `/home/successbrian/scripts/pipeline_healthcheck.py` | Pipeline health monitoring script |
| `devops/alert-resolution-tracking/SKILL.md` | New skill for alert resolution |
| `devops/fix-registry/SKILL.md` | Updated with resolution tracking |
| `devops/lyra-auto-healing/SKILL.md` | Updated with resolution integration |
| `devops/production-alert-remediation/references/alert-resolution-integration-patterns.md` | Integration patterns |

## Verification Results

- **Alert Resolution Table**: 22 alerts, all resolved
- **Pipeline Healthcheck Cron**: Created (52b556c8469f, every 2 hours)
- **Cron Jobs**: All pinned to `kilo-auto/free` model
- **Disk**: 491G → 542G free (69% used)
- **RAM**: 16Gi → 13Gi used, 76Gi available
- **vera_enricher**: INACTIVE (expected - exits when queue empty)
- **MSV Services**: 8/8 active
- **A2A Hub**: 19 agents, all active

## System Now Has True Self-Healing

1. **Detects** problems (Lyra watches KPIs, detects output stalls)
2. **Fixes** problems (auto-restarts, fallback activation, cron recovery)
3. **Resolves** alerts (alert_resolution system marks fixes in knowledge_bridge/agent_dreams)
4. **Cleans** indicators (removes stale alerts, purges old data, conserves resources)
5. **Conserves** RAM/disk (automated cleanup of loops, temp files, orphaned services)

No more stale alerts lingering in communication channels after fixes. The system now completes the full loop: **detect → fix → resolve → clean → conserve**.