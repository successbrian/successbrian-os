# pgbouncer Active + Disabled — Sep 18 2026

## State
pgbouncer.service reported `active (running)` AND `disabled` simultaneously:
- `systemctl is-active pgbouncer` → `active`
- `systemctl is-enabled pgbouncer` → `disabled`
- Started at 18:32:20 CDT (was previously masked per SOUL.md, was unmasked+restarted)
- TCP port 6432 serving connections (verified via psql connection test)
- Running as PID 4717

## Root Cause
pgbouncer was masked (Unix socket conflict between systemd and manual instance). Someone unmasked and restarted it, but never re-enabled it for boot persistence. The manual TCP instance runs fine but won't auto-start on reboot.

## Cron Constraint
`systemctl enable pgbouncer` fails from cron with "Permission denied" / "Interactive authentication required" — requires root. Cannot be enabled from cron context.

## Action Taken
- Verified service is functional (TCP connections working, psql connects through it)
- Flagged in :30 analysis report as "disabled — needs root to enable for boot persistence"
- Did NOT claim as fixed

## Verification
```bash
systemctl is-active pgbouncer    # → active
systemctl is-enabled pgbouncer   # → disabled (the problem)
ss -tlnp | grep 6432            # → listening
psql -h 127.0.0.1 -p 6432 -U successbrian -d ecosystem_central -c "SELECT 1"  # → works
```

## See Also
- Service Mask vs Manual Instance section in SKILL.md (masked ≠ down)
- Disabled + Failed Services section (failed+disabled pattern)
