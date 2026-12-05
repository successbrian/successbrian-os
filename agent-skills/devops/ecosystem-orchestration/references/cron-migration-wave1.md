# Cron Migration Wave 1 — July 20, 2026

Moved 15 `no_agent=True` scripts from Hermes profile cron to system `/etc/cron.d/sbos-script-runners`.

## What Was Migrated

| Script | Schedule | Origin Profile | Notes |
|--------|----------|----------------|-------|
| `collaboration_monitor.py` | `*/2 * * *` | altair | Absolute path, pure Python/psql/curl |
| `zoom-tracker-healthcheck.sh` | `*/5 * * *` | oliabo-drjerry-zoom | Pure bash, server watchdog |
| `cron_watchdog.py` | `*/30 * * *` | dealsdesk | Deal API/DB health check |
| `check-scout-health.sh` | `0 7 * *` | altair | Daily scout inventory via psql |
| `cycle_improve.py` | `0 */4 * *` | altair (runs /home/dealsdesk/) | Grading quality analysis |
| `daily_verification_full.py` | `0 12 * *` | dealsdesk | **Needs PG_HOST/PG_USER/PG_PASS env vars** — was already broken in Hermes (wrong path) |
| `daily_knowledge_sync.py` | `0 17 * *` + `5 6 * *` | altair | AnythingLLM knowledge sync (2x daily) |
| `content_gap_scout.py` | `0 */8 * *` | altair | Content gap finder |
| `sipology_refugee_agent.py` | `0 */4 * *` | altair | Sipology refugee capture |
| `check_knowledge_bridge.sh` | `15 * * *` | altair | Knowledge bridge health |
| `lyra_cron_health.py` | `30 0 * *` | altair | Nightly cron health audit |
| `status_master.py` | `30 0 * *` | altair | Agent status master check |
| `lyra_watchdog.py` | `*/10 * * *` | altair | Lyra auto-restart (DEEPSEEK_API_KEY not set globally — degrades gracefully) |

## Disabled Hermes Side

15 jobs paused across altair, dealsdesk, and oliabo-drjerry-zoom profiles with `paused_reason: 'migrated to system cron /etc/cron.d/sbos-script-runners'`.

## Not Migrated (deferred to Wave 2)

- **Oliabo-Edina fleet** (~35 scripts: micro-scrapes, NPI scrapers, source discovery, MSV queue etc.) — all use relative paths and profile `.env` that need resolution
- **Oliabo-Lead scripts** (nationwide pulls, followup sync, Fresno MSV feed) — same issue
- **Gotbackup dream cycle** — lightweight but relative path

## Lessons Learned

1. **Script path resolution:** Hermes cron scripts use relative paths resolved against the profile's `scripts/` directory. System cron needs absolute paths.
2. **Env var gaps:** Scripts that get `PG_HOST`/`PG_USER`/`PG_PASS` from the Hermes profile runtime context won't have them under system cron. Check with `grep -c "os.environ" script.py` before migrating.
3. **Double-fire prevention:** Always disable (not delete) the Hermes-side job — set `enabled: False, state: 'paused', paused_reason: 'migrated to system cron'`. This preserves the job config for rollback.
4. **Log consistency:** Centralize logs in `/var/log/sbos/` — one file per logical script group.
