# Crash Loop Detection and Handling Patterns (Sep 5, 2026)

## Observed Behavior

During monitoring runs on Sep 5, 2026, the enrichment service monitor successfully detected and handled services in crash loops, specifically:

- `verified-msv-scraper@7.service` and `verified-msv-scraper@8.service` were observed in "activating (auto-restart)" state with exit code 1/FAILURE
- The monitor's crash loop detection logic correctly identified these services as needing restart
- Services were successfully restarted using the "already inactive" path (reset-failed + start) to avoid D-Bus timeouts
- After restart, all services showed as active with processes running

## Crash Loop Detection Logic

The monitor detects crash loops by checking:

1. **Service State**: Using `systemctl show <service> --property=ActiveState --value`
   - Services in "activating" or "failed" state are candidates for crash loop detection

2. **Recent Restart Timestamp**: For services in activating/failed state, checks:
   - `ActiveEnterTimestamp` - if service was started within last 2 minutes, likely in crash loop
   - `NRestarts` property - if restart count > 0 and service is failed, indicates crash loop

3. **Decision Logic**: If either condition is true, the service is marked for restart regardless of current activity status

## Restart Handling for Crash Loop Services

For services detected in crash loops:

1. **State Check**: First verifies if service is currently active via `systemctl is-active`
2. **If inactive**: Uses "already inactive" path:
   - `sudo systemctl reset-failed <service>` (clears failed state)
   - `sudo systemctl start <service>` (starts service directly, avoids D-Bus timeout on stop)
3. **If active but unhealthy**: Uses timeout-protected restart:
   - `sudo timeout 25 systemctl restart <service>`
   - Falls back to stop+reset+start sequence if timeout occurs
4. **Verification**: Waits 10 seconds, then verifies service is active with `systemctl is-active`

## Sep 5, 2026 Instance

From the monitor logs:
- verified-msv-scraper@7.service: Showing "activating (auto-restart)" since 13:11:35 CDT, restart counter at 2
- verified-msv-scraper@8.service: Showing "activating (auto-restart)" since 13:11:40 CDT  
- Both services were successfully restarted by the monitor
- After restart, both services showed as "active" with processes running

## Key Takeaways

1. The crash loop detection logic is working correctly - it identifies services stuck in activating/failed states with recent restart attempts
2. The restart handling properly avoids D-Bus timeouts by checking service state before attempting operations
3. Services that were in crash loops can be successfully returned to healthy state with the monitor's restart logic
4. Post-restart verification is critical - the monitor waits and checks both service status and process count

This pattern represents a reliable approach to handling services that are stuck in restart loops due to transient failures (such as temporary database connectivity issues or external API rate limiting).