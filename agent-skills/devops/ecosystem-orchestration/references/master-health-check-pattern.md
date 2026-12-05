# Master Health Check Pattern — Mode-Aware, Schedule-Aligned

**Created:** August 9, 2026
**Session:** Altair pre-flight deep check + proactive monitoring setup
**File:** `/home/successbrian/scripts/master_health_check.py`

## Overview

Replaced the generic 30-minute cron health check with a **mode-aware** system that runs different check suites at different times, aligned with Brian's actual schedule. Each mode produces the right depth of analysis for when Brian will see it.

**NEW (Aug 9):** All structured data now stored in PostgreSQL (SBOS), not .md files. .md only for human reading.

## Modes & Schedule

| Mode | Trigger | Depth | Purpose |
|------|---------|-------|---------|
| `morning` | 6:00 AM Mon/Tue/Thu/Fri | Light infrastructure + pipeline | Pre-Crew 2 snapshot |
| `evening` | 4:30 PM Mon/Tue/Thu/Fri | Pipeline velocity + deal flow + overnight prep | Post-Crew 2 / pre-Idemia |
| `wednesday-am` | 6:00 AM Wed | Deep infrastructure + model fleet + disk/memory | Day-off deep dive |
| `wednesday-pm` | 4:30 PM Wed | Mid-week pipeline deep-dive + scout audit | Mid-week course correction |
| `saturday-deep` | 5:00 AM Sat | **FULL DEEP DIVE** — everything + huddle prep | Saturday huddle foundation |
| `sunday-late` | 12:30 AM Sun | Pre-Idemia overnight health + weekend summary | Before Idemia shift |

## Mode Check Matrix

| Check | morning | evening | wed-am | wed-pm | sat-deep | sun-late |
|-------|---------|---------|--------|--------|----------|----------|
| Cron ticker | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Fallback providers | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| DeepSeek balance | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Model-less cron jobs | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Lyra monitor | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| DealsDesk services | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| A2A hub | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Swap/memory | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Disk | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Ollama models | | | ✅ | | ✅ | |
| Model fleet | | | ✅ | | ✅ | |
| Git repos | | | ✅ | | ✅ | |
| Systemd failures | | ✅ | ✅ | ✅ | ✅ | |
| Pipeline health | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Oliabo cities | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Marketplace velocity | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| SearXNG queue | | ✅ | | ✅ | ✅ | |
| Deal pipeline | | ✅ | | ✅ | ✅ | |
| Cron recent | | ✅ | | ✅ | ✅ | |
| Scout health | | | | ✅ | ✅ | |
| Enrichment detailed | | | | | ✅ | |
| Revenue streams | | | | | ✅ | |
| Agent ecosystem | | | | | ✅ | |
| Knowledge bases | | | | | ✅ | |
| Backup status | | | | | ✅ | |

## Crontab (System-Level, Not Hermes Profile)

```bash
# Weekday mornings (before Crew 2 at 7:30) - Mon,Tue,Thu,Fri
0 6 * * 1,2,4,5 /usr/bin/python3 /home/successbrian/scripts/master_health_check.py --mode morning >> /home/successbrian/logs/master_health_check.log 2>&1
# Weekday evenings (after Crew 2, before Idemia at 5:30) - Mon,Tue,Thu,Fri
30 16 * * 1,2,4,5 /usr/bin/python3 /home/successbrian/scripts/master_health_check.py --mode evening >> /home/successbrian/logs/master_health_check.log 2>&1
# Wednesday - 6am (day off) - DEEP infrastructure
0 6 * * 3 /usr/bin/python3 /home/successbrian/scripts/master_health_check.py --mode wednesday-am >> /home/successbrian/logs/master_health_check.log 2>&1
# Wednesday - 4:30pm - mid-week pipeline deep-dive
30 16 * * 3 /usr/bin/python3 /home/successbrian/scripts/master_health_check.py --mode wednesday-pm >> /home/successbrian/logs/master_health_check.log 2>&1
# Saturday - 5am (pre-huddle routine) - FULL DEEP DIVE + huddle prep
0 5 * * 6 /usr/bin/python3 /home/successbrian/scripts/master_health_check.py --mode saturday-deep >> /home/successbrian/logs/master_health_check.log 2>&1
# Sunday - 00:30 (before Idemia at 2am) - overnight health + weekend summary
30 0 * * 0 /usr/bin/python3 /home/successbrian/scripts/master_health_check.py --mode sunday-late >> /home/successbrian/logs/master_health_check.log 2>&1
```

## Key Design Decisions

1. **No recursive mode calls** — Each mode runs its checks directly to avoid duplicate headers and double-counting issues.
2. **Saturday Deep Dive generates huddle prep** — The 5am Saturday run produces data stored in `altair.sbos_huddle_prep` (JSONB) with:
   - Executive summary with critical/warning classification
   - Key Metrics Dashboard (Oliabo, Marketplace, Pipeline, DealsDesk, Revenue, Scouts, Models, System)
   - Huddle Agenda (6 items, 60 min suggested)
   - Decisions Needed (checkbox format)
   - Also writes `.md` for human reading (backward compat)
3. **Auto-fixes run in all modes** — MSV service restarts, holehe-social-finder handling
4. **Alert routing** — Issues → knowledge_bridge (meghan-alpha + all) + A2A hub
5. **Exit codes** — 0=healthy, 1=warnings, 2=critical (for cron monitoring)

## Saturday Huddle Prep — SBOS Storage

**Primary:** `altair.sbos_huddle_prep` table
```json
{
  "prep_date": "2026-08-09",
  "mode": "saturday-deep",
  "executive_summary": "⚠️ **3 WARNINGS** — review in huddle",
  "critical_issues": [],
  "warnings": ["DeepSeek HTTP 402...", "Marketplace active listings...", "Systemd failed units: 9"],
  "auto_fixes": [],
  "key_metrics": {...},
  "agenda": [...],
  "decisions_needed": [...],
  "raw_content": "# 🏔️ Saturday Huddle Prep...\n..."
}
```

**Training:** `altair.sbos_training` (12 sections, 7 categories)

## Auto-Fixes (All Modes)

1. **MSV Enrichment Workers** — Restarts maigret-enricher, vera_enricher, thatsthem-scraper if not active
2. **holehe-social-finder** — Handles `activating` state correctly (normal cooldown), only restarts if `failed`
3. **Cron Ticker** — Attempts restart if not running

## Verification

All 6 modes verified with automated test:
- No duplicate/cross-contaminated mode headers
- Valid exit codes
- Saturday huddle prep generated with all 4 required sections
- SBOS tables populated correctly

## Integration Points

- **Logs:** `/home/successbrian/logs/master_health_check.log`
- **Status:** `/home/successbrian/.openclaw/workspace/agents/altair/health_status.md`
- **Reports:** `/home/successbrian/.openclaw/workspace/agents/altair/reports/health-YYYYMMDD-HHMM-mode.md`
- **Huddle Prep (SBOS):** `altair.sbos_huddle_prep` table
- **Huddle Prep (.md):** `/home/successbrian/.openclaw/workspace/agents/altair/saturday_huddle_prep.md` (backward compat)
- **Alerts:** knowledge_bridge (altair-health source) + A2A to meghan-alpha

## Related Patterns

- `cron-freeze-recovery.md` — fallback_providers fix that unblocked the ticker
- `production-based-monitoring.md` — Brian's "is it producing" 2-hour SLA rule
- `pre-huddle-infrastructure-assessment.md` — Mandatory 8-point check before huddles
- `pipeline-pulse-monitor.md` — Output-based heartbeat architecture
- `cross-vp-huddle-system.md` — Cross-VP huddle system reference