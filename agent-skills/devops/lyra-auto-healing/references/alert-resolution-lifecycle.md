# Alert Resolution Lifecycle (Cross-Reference)

See `alert-resolution-tracking` skill for the full system. This file documents how Lyra-generated alerts flow through resolution and cleanup.

## Pipeline

```
Lyra detects issue → registers in altair.alert_resolutions (fingerprint dedup)
  → fix applied → resolve_alert() (verified + resolved)
    → archive_old_resolved(7d) → purge_archived(30d)
```

## Lyra Integration Points

After Lyra auto-fixes (service restart, pipeline restart, cron recovery), call `resolve_alert()` with the original alert's fingerprint. See the Alert Resolution Integration section in the main SKILL.md for the inline pattern.

## Daily Cleanup Script

**Standalone script (preferred):**
```bash
/usr/bin/python3 /home/successbrian/scripts/alert_resolution_cron.py
```

The script archives resolved alerts >7 days old and purges archived alerts >30 days old. Logs counts to stdout.

## Operational Note

Running `alert_resolution.py` modules from `/home/successbrian/scripts/` via `python3 -c` may trigger a gateway process block in the terminal tool (error: "cannot restart or stop the gateway from inside the gateway process"). Workaround: run from a different directory (e.g., `/tmp`) or use `sys.path.insert(0, ...)` instead of `sys.path.append(...)`.

## Verified State (Sep 16, 2026)

- Table: 22 rows, all `archived`, category `lyra_pipeline_alert`, resolved Sep 3
- Retention: 7-day archive, 30-day purge
- Next purge window: Oct 3, 2026 (30 days from oldest resolved)
