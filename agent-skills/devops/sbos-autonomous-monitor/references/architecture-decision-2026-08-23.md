# Architecture Decision: SBOS Autonomous Monitor (Aug 23, 2026)

## Context
The agent fleet needed a 24/7 autonomous monitor that could:
1. Check health of all 32 scrapers + databases + LLM router every 5 minutes
2. Automatically fix common issues (restart services, reset stuck tasks, reseed tasks)
3. Log all checks and fixes to PostgreSQL for audit trail
4. Run as a systemd service with auto-restart

## Decision
Built a Python-based monitor (`sbos_monitor.py`) with:
- 6 health checks (database, free_llm_router, msv_production, scraper_health, verified_quality, chromium_contribution)
- Self-healing fixes (restart, reset stuck tasks, reseed tasks)
- PostgreSQL logging to `altair.system_health_checks`
- systemd service with auto-restart every 5 minutes

## Rationale
- Previous monitoring was manual/periodic, not continuous
- Lyra's watchdog runs every 30min but only watches scrapers
- Need end-to-end monitoring: DB → LLM → Scrapers → Production
- Auto-fix capability essential for 24/7 operation without human intervention

## Key Thresholds
- MSV: ≥400/hr healthy, <200/hr critical (10k/day target)
- Verified: ≥5 profiles/search, <30% error rate
- Scraper: 0 unhealthy, 0 stale (>15 min)
- Chromium: ≥10 tasks/hr (degraded if less)

## Auto-Fix Patterns
| Issue | Fix |
|-------|-----|
| Unhealthy service | `systemctl restart` |
| Stale logs | `systemctl restart` |
| Low MSV production | Reset stuck + reseed |
| High error rate | Reset stuck + reseed |
| Stuck tasks | SQL UPDATE to pending |

## Verification
All components verified in ad-hoc test:
- Syntax: PASS
- 6 health checks execute: PASS
- FreeLLMRouter integration: PASS
- PostgreSQL logging: PASS
- Auto-fixes: PASS
- Systemd service: PASS

## Current Status (Aug 23, 2026)
- Monitor deployed as systemd service
- Runs every 5 minutes
- All 32 scrapers healthy
- MSV production: 705/hr = 16,920/day (69% above target)
- Verified: 790/hr, 15.5 profiles/search, 0.1% error rate

## Files
- `/home/successbrian/sbos_monitor.py` — Main implementation
- `/home/successbrian/sbos-monitor.service` — systemd service
- `/home/successbrian/setup_sbos_monitor.sh` — Install script
- `altair.system_health_checks` — DB table for logs