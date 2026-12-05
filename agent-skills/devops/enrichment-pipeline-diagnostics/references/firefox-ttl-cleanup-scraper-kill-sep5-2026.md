# Firefox TTL Cleanup Kills Playwright Scrapers — Sep 5, 2026

## Incident Summary

At 17:30:30 CDT, all 28 scraper services (`msv-scraper@1-20` + `verified-msv-scraper@1-8`) died simultaneously with:
```
Active: inactive (dead) since Sat 2026-09-05 17:30:30 CDT
Process: 18912 ExecStart=... (code=killed, signal=HUP)
```

## Root Cause

The root cron runs `/usr/local/bin/firefox-ttl-cleanup.sh` at :30 past every hour (07:30, 13:30, 17:30, 19:45...). The script:
1. Finds Firefox/Chromium processes older than 6 hours (`MAX_AGE_HOURS=6`)
2. Kills them via `kill -9` (SIGKILL)

```bash
# From firefox-ttl-cleanup.sh lines 29-35
while read -r pid elapsed rss cmd; do
    AGE_SEC=$(etime_to_seconds "$elapsed")
    if [ "$AGE_SEC" -gt "$MAX_AGE_SEC" ]; then
        kill -9 "$pid" 2>/dev/null && KILLED=$((KILLED + 1))
    fi
done < <(ps -eo pid,etime,rss,cmd --width 400 --no-headers | grep -E '[f]irefox.*(playwright|headless|juggler)')
```

The `msv-scraper@*.service` and `verified-msv-scraper@*.service` units use Playwright with Firefox/Chromium headless. When the cleanup script `kill -9`s the browser process:
- The Playwright context crashes
- The Python parent process receives `SIGHUP` (process group teardown)
- systemd reports `code=killed, signal=HUP`
- The units have `Restart=on-failure` but `kill -9` bypasses systemd — the unit enters `inactive (dead)`

## Affected Services

| Service Group | Count | Pattern |
|--------------|-------|---------|
| `msv-scraper@1-20` | 20 | Playwright Firefox |
| `verified-msv-scraper@1-8` | 8 | Playwright Firefox |
| `msv-firefox@1-8` | 8 | Playwright Firefox (survived - newer PIDs?) |

Total: **28 scraper services killed in one cron run**

## Monitor Response

The `enrichment_service_monitor.py --once` ran at 17:32:47 and correctly:
1. Detected all 28 services as inactive
2. Restarted 8 `verified-msv-scraper` + 4 `msv-scraper` before hitting 300s timeout
3. Remaining 16 `msv-scraper@5-20` required manual restart

**Timeout math**: ~25s/service (10s start + 15s verify) × 30 services = 12.5min > 300s timeout.

## Mitigations

### Option 1: Exclude systemd-managed browser PIDs (Recommended)
Modify `firefox-ttl-cleanup.sh` to skip processes in systemd cgroups for scraper units:
```bash
# Check if PID belongs to a known scraper unit
if systemctl status --no-pager | grep -q "$pid"; then
    continue  # skip systemd-managed
fi
```

### Option 2: Increase MAX_AGE_HOURS
Set `MAX_AGE_HOURS=12` or higher to exceed scraper cycle time. Risk: stale browsers accumulate.

### Option 3: Dedicated browser pool
Run scrapers with a dedicated Playwright browser instance the cleanup ignores (different binary/profile path).

## Monitor Timeout Fix Needed

**File**: `/home/successbrian/.hermes/profiles/altair/skills/devops/enrichment-service-monitor/scripts/enrichment_service_monitor.py`

Current sequential restart: `time.sleep(10)` + `time.sleep(15)` = 25s per service.

**Fixes**:
1. Parallelize restarts with `asyncio` or thread pool (max 5 concurrent)
2. Reduce verification sleeps: 5s start + 5s verify = 10s/service
3. Skip verification for services known to start fast (scrapers)
4. Batch restart: `sudo systemctl reset-failed SVC1 SVC2 ... && sudo systemctl start SVC1 SVC2 ...`

## DeepSeek Negative Balance = Hard Stop

Concurrent with the Firefox cleanup incident, DeepSeek API balance was **−$0.35** (per SOUL.md 24h learnings, Sep 4 22:40 UTC). This is a confirmed hard stop:

- `is_available=false` from DeepSeek API
- CloudFront blocks `platform.deepseek.com/account` → auto-top-up impossible
- Manual top-up required at `platform.deepseek.com/account`
- `vera_enricher` cannot process tasks even if queue fills

**Monitor behavior**: Correctly treats `vera_enricher` as "inactive by design" when 0 pending tasks. But if tasks accumulate (e.g., from `enrichment-monolith`), they will stall until balance restored.

**DeepSeek API key location**: `/vibecoder/.env` (used by `vera_enricher.service` via `EnvironmentFile=/vibecoder/.env`) — NOT in Hermes profile `.env` files.

## Diagnostic Queries

```sql
-- Check for mass SIGHUP deaths in journal
SELECT * FROM systemd_journal 
WHERE message ILIKE '%signal=HUP%' 
  AND timestamp > NOW() - INTERVAL '1 hour';

-- Verify all scraper services are active
SELECT service_name, is_active 
FROM enrichment_service_status 
WHERE service_name LIKE 'msv-scraper@%' 
   OR service_name LIKE 'verified-msv-scraper@%';

-- Check pending tasks for vera_enricher
SELECT COUNT(*) FROM people.tasks 
WHERE task_type = 'vera_enrich' AND status = 'pending';
```

## Timeline

| Time (CDT) | Event |
|------------|-------|
| 17:30:01 | Root cron launches `firefox-ttl-cleanup.sh`, `healthcheck.sh`, `memory-watchdog.sh` |
| 17:30:30 | All 28 scraper services killed (SIGHUP) |
| 17:30:01-17:30:30 | `enrichment_service_monitor.py` ran at 16:05-16:08 (previous cycle) — saw timeouts on vera_enricher task query |
| 17:32:47 | Monitor re-run (this session) — detected 28 inactive services |
| 17:32:47-17:37:47 | Monitor restarted 12 services, hit 300s timeout |
| 17:38+ | Manual restart of remaining 16 msv-scraper@5-20 |
| 17:41 | All 48 monitored services active (1 deactivating transiently) |

## Related

- `references/throughput-stall-blindspot-sep5-2026.md` — Credit-gated stall (DeepSeek negative balance)
- `references/msv-garbage-names-cleanup.sql` — Scheduled cleanup that reduces scraper load
- `enrichment-service-monitor` skill — The monitor script that responded to this incident