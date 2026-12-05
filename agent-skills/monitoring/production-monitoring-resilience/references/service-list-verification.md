# Service List Verification for Monitoring Skills

## Purpose
Ensure monitoring scripts have comprehensive service lists that cover all systemd units that should be monitored on restart.

## Key Principle
The SERVICES list in monitoring scripts must be comprehensive and in sync with actual systemd units on the system. Missing services will not be checked during restart, causing blind spots in monitoring.

## Verification Checklist
1. **Complete Coverage**: The SERVICES list must include ALL active systemd service units that should be monitored
2. **No Duplicates**: No duplicate entries in the SERVICES list
3. **Proper Format**: All entries must end with `.service` and use `@-template` syntax for parameterized services
4. **Service Status Check**: The monitor must check `is_active()` for each service before deciding to restart

## Common Pitfalls
- Missing services in SERVICES list (most common)
- Outdated service names after system changes
- Duplicate entries causing confusion
- Services that are present but disabled (should still be in list if monitoring is intended)

## Fix Pattern
When new services are added to the system:
1. Verify the service exists: `systemctl list-unit-files | grep <service_name>`
2. Add the service to the SERVICES list in the monitoring script
3. Verify the service is active: `systemctl is-active <service_name>`
4. Update any related configuration that depends on the service count

## Example Fix (from enrichment-service-monitor)
Added `wildcard-worker@11.service` and `wildcard-worker@12.service` to SERVICES list after discovering they were:
- Disabled (not running)
- Missing from the SERVICES list
- Critical for BBB enrichment monitoring

## Related Skills
- `enrichment-service-monitor` - Primary skill using this pattern
- `production-monitoring-resilience` - Related skill with schema verification principles
- `service-monitor-verification` - General pattern for service monitoring verification