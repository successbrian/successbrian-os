# D-Bus Connection Exhaustion Fix (Sep 2026)

## Issue
When running the enrichment service monitor (or other scripts that check many systemd services rapidly), you may encounter:
- `Failed to retrieve unit state: No buffer space available` from systemctl commands
- Journal entries: `[system] The maximum number of active connections for UID 1000 has been reached (max_connections_per_user=256)`
- Script timeouts or failures when checking service status

## Root Cause
The enrichment service monitor script checks 53+ services, making multiple systemctl calls per service. Each systemctl operation can create a D-Bus connection, and the default limit is 256 connections per user.

## Fix Applied
1. Increased the per-user D-Bus connection limit from 256 to 4096
2. Created `/etc/dbus-1/system.d/99-max-connections.conf` with:
   ```xml
   <busconfig>
     <limit name="max_connections_per_user">4096</limit>
   </busconfig>
   ```
3. Restarted the dbus service: `sudo systemctl restart dbus`

## Verification
After applying the fix:
- `systemctl is-active <service>` commands work without "No buffer space available" errors
- D-Bus connection count for user drops significantly (from 1900+ to reasonable levels)
- Enrichment service monitor completes successfully without timeouts

## Prevention
For scripts that check many services:
- Consider batching service checks
- Add delays between checks if checking many services
- Monitor D-Bus connection count: `sudo lsof -u $(whoami) | grep dbus | wc -l`

## Related
- enrichment-service-monitor skill
- DeepSeek balance hard stop (vera_enricher inactivity is expected when balance < 0)