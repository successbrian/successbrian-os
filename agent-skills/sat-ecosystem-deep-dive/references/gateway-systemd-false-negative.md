# Gateway Systemd False Negative — Sep 19 2026

## Pattern: All Gateways Report FAILED While Processes Run Fine

**CONFIRMED Sep 19 2026**: All 14 user-level `hermes-gateway-*` services showed `FAILED` (exit-code, since Sep 11) and `DISABLED` in systemd. Yet 9 gateway processes were actively running as orphans via `hermes_cli.main gateway run --replace` (PIDs 21624, 20492, 7752, 7182, 7162, 7150, 5517, 4747, 4745).

### Detection
```bash
# systemd says DEAD
systemctl --user status hermes-gateway-altair.service  # FAILED since Sep 11

# But processes are alive and working
ps aux | grep "hermes.*gateway run" | grep -v grep  # 9 processes running

# Cross-check all gateway services
for svc in $(ls /etc/systemd/system/hermes-gateway-*.service 2>/dev/null | xargs -I{} basename {} .service); do
  running=$(ps aux | grep "gateway run" | grep -c "$svc" || echo 0)
  systemd_status=$(systemctl --user is-active "hermes-gateway-$svc" 2>/dev/null || echo "unknown")
  echo "$svc: systemd=$systemd_status, processes=$running"
done
```

### Why This Happens
- User-level systemd services (`~/.config/systemd/user/`) can enter FAILED state but processes started via `--replace` or direct invocation continue running
- These orphan processes have no systemd supervision — if they crash, nothing restarts them
- Lyra watchdog checks `systemctl is-active` → reports FALSE alarms for all gateways

### Critical Implication
**If all 9 orphan gateway processes die simultaneously, ALL A2A agent communication stops with NO alert** because systemd was already reporting "failed" and Lyra wasn't detecting the actual processes.

### Resolution (requires foreground session)
```bash
# Investigate why gateways fail at startup
journalctl --user -u hermes-gateway-altair.service --since "Sep 11" --no-pager

# Re-enable services (cannot do from cron)
sudo systemctl --user enable hermes-gateway-altair.service
sudo systemctl --user start hermes-gateway-altair.service
```
