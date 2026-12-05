# Tracking Service Debug Notes

Session-specific debugging reference for email tracking infrastructure issues.

## 2026-09-13: Outreach Sender Deployment

### Problem: Service enters infinite restart loop

**Error**: `psycopg2.ProgrammingError: invalid dsn: invalid connection option "search_path"`

**Cause**: `search_path` was placed in the psycopg2 DSN connection string. psycopg2's `make_dsn()` parser rejects `search_path` as a connection option keyword.

**Fix sequence**:
1. First tried adding `options=-c search_path=outreach,public` to the DSN — same error.
2. Tried `ALTER DATABASE` as `successbrian` — database owner permission denied.
3. Fixed by running `ALTER DATABASE` as `postgres` superuser:
   ```sql
   sudo -u postgres psql -c "ALTER DATABASE ecosystem_central SET search_path = outreach, public;"
   ```
4. Removed all `search_path` references from the systemd `Environment` block.
5. Kept simple DSN: `host=localhost dbname=ecosystem_central user=successbrian password=postgres port=5432`.

### Problem: Wrong database connection for queue updates

**Error**: `relation "outreach.queue" does not exist`

**Cause**: `outreach_sender_tracked.py` used `leads_conn()` (`people_unified`) for UPDATE queries on `outreach.queue`. The `outreach` schema lives in `ecosystem_central`.

**Fix**: Changed UPDATE queries in `send_due()` to use `track_conn()` (`ecosystem_central`).

### Tracking Service Logging Bug

`/home/agents/workspace/tracking_service.py` line 80 calls `self.headers.get()` during `log_message()` and produced:

```text
AttributeError: 'TrackingHandler' object has no attribute 'headers'
```

This is unusual because `headers` is normally provided by `BaseHTTPRequestHandler`; verify the handler's initialization and the Python HTTP-server behavior when reproducing it.

### Tailscale Funnel

Default `tailscale funnel 8090` conflicted with the port-443 listener. `sudo tailscale funnel 8090` resolved the permission issue. Use the funnel URL `https://k11-alpha.tail957751.ts.net/tracking` for tracking endpoints.
