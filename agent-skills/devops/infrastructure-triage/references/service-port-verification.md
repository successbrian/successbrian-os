# Service Port Verification Pattern

When a service appears unresponsive or is returning connection refused errors, always verify what port the service is actually bound to before assuming the default port.

## Common Scenario
- Service configured to run on port X
- Monitoring/checking scripts check port X
- Service actually bound to port Y (due to configuration change, port conflict, etc.)
- Checks fail with connection refused
- False negative: service is healthy but on wrong port

## Verification Steps
1. Check what ports the service is listening on:
   ```bash
   # Using ss
   ss -tlnp | grep <service-name-or-process>
   
   # Using netstat (if available)
   netstat -tlnp | grep <service-name-or-process>
   
   # Using lsof
   lsof -i :<assumed-port>  # Check if anything is on assumed port
   lsof -i -sTCP:LISTEN -P  # List all listening ports
   ```

2. Check service configuration files for port settings
3. Verify actual binding vs. expected binding
4. Update monitoring/scripts to check the correct port
5. If port changed due to conflict, resolve the conflict or update service config

## Example from AnythingLLM Incident (Sept 3 2026)
- Assumed port: 3001 (based on old documentation/checks)
- Actual port: 3000 (service was bound here)
- Evidence:
  - `curl -s -m 5 http://127.0.0.1:3001/api/v1/auth` → Connection refused
  - `ss -tlnp | grep :3000` → SHOWED node process listening on *:3000
  - `curl -s -m 5 http://127.0.0.1:3000/api/v1/auth` → Returns HTML response
  - `curl -s -m 5 http://127.0.0.1:3000/api/ping` → Returns `{"online":true}`

## Prevention
- Document actual service ports in infrastructure documentation
- Include port verification in service health check scripts
- Use service discovery or registration when possible (rather than hardcoded ports)
- When deploying services, verify the port they actually bind to (not just what config says)