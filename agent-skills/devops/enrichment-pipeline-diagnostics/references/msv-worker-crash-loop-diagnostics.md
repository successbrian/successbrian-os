# MSV Worker Crash Loop Diagnostics

## Incident: Sep 15 2026 (18:25–18:46)

msv-worker@1/2/3 entered a rapid crash loop — ~20 restart cycles in 21 minutes, exit code 1, no Python tracebacks in journald. All three self-recovered via systemd Restart=on-failure by 18:46.

## Key Diagnostic Pattern

**Monitor ERROR entries ≠ ongoing failure.** When msv-worker@* services crash in a loop, the monitor generates ERROR log entries every 5-min cycle trying to restart them. But systemd's Restart=on-failure handles recovery independently.

### Quick triage when seeing monitor ERRORs for msv-worker:
1. Check current status: `systemctl is-active msv-worker@N`
2. Check restart counter: `journalctl -u msv-worker@N --no-pager | grep "restart counter"`
3. If Restart counter resets (cycles back to 1) → self-recovering, monitor ERRORs are noise
4. If Restart counter climbs monotonically → persistent failure, escalate

### Crash characteristics observed:
- Exit code: 1 (generic, no Python traceback in journald)
- Duration: crash loops can sustain for 20+ minutes
- Recovery: automatic via systemd Restart=on-failure
- Monitor detection: 5-min timer cycle catches recovery

## Reference Commands

```bash
# Crash rate in last hour
journalctl -u "msv-worker@1.service" --no-pager --since "1 hour ago" | grep "FAILED" | wc -l

# Restart counter trajectory
journalctl -u "msv-worker@1.service" --no-pager | grep "restart counter" | tail -5

# Check if services are self-recovering
for n in 1 2 3; do echo "msv-worker@$n: $(systemctl is-active msv-worker@$n 2>/dev/null), restarts: $(journalctl -u msv-worker@$n --no-pager | grep -c "restart counter")"; done
```