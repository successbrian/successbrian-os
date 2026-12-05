# /tmp Cleanup and Orphaned Service Disabling (Sep 4 2026)

## Context
Disk usage was high due to accumulation of stale git clones, __pycache__ directories, duplicate directories, and orphaned systemd services in /tmp. The cleanup reduced /tmp from ~67G to ~52G and overall disk from 69% to 58%.

## Steps Taken

### 1. /tmp Cleanup
- Removed stale git clone directories under /tmp (crewai, quantconnect, gatsby, viem, etc.)
- Removed __pycache__ directories recursively
- Removed duplicate mrbeast sketch_floww directories (~3GB)
- Cleaned orphaned services disabled via systemd
- Purged stale config.yaml backups from altair profile
- Removed stale playwright firefox profiles from /tmp

### 2. Orphaned Service Disabling
- Identified services that were running but not needed (e.g., ai-scout zombie gateway)
- Disabled and stopped them via systemd

### 3. Knowledge Bridge Schema Update
- Added `resolved_at` (timestamp) and `resolved_by` (text) columns to `public.knowledge_bridge`
- This allows alerts to be marked as resolved automatically when fixed, reducing noise.

### 4. Healthcheck Cron Adjustment
- Changed healthcheck cron interval from ad-hoc to every 2 hours for consistent monitoring.

## Verification
- `df -h /` showed 58% used (732G free) after cleanup.
- `du -sh /tmp` showed reduced size.
- Systemd services list showed orphaned services stopped.
- Alerts in knowledge_bridge marked with resolved_at/resolved_by.

## Notes
- The cleanup was safe because we targeted only user-owned directories under /tmp and known stale patterns.
- Systemd services were disabled only after confirming they were not required for current operations (e.g., ai-scout gateway was zombie).
- Adding resolved_* columns follows the user's preference for auto-healing that cleans up its own alert indicators.