# Systemd User/System Dual-Instance Collision

## Symptom
A service is in a rapid restart loop with `status=216/GROUP` and:
```
Failed to determine supplementary groups: Operation not permitted
```
Restart counter climbs every 30s. The service never makes progress.

## Root Cause
The same service exists in **both**:
- `/etc/systemd/system/<service>.service` (system instance)
- `~/.config/systemd/user/<service>.service` (user instance, managed by `systemd --user`)

Both instances try to start the same binary. The user instance lacks permissions
to set supplementary groups (`Operation not permitted`), crashes immediately,
and systemd restarts it on a loop. The system instance may run fine but never
gets a chance to stabilize.

## Diagnostic
```bash
# 1. Check for user instance
systemctl --user list-unit-files '<service>*' --no-pager
systemctl --user list-units '<service>*' --no-pager --all

# 2. Check system instance
systemctl list-unit-files '<service>*' --no-pager
systemctl status <service>.service --no-pager
```

If the user instance shows `loaded` or `activating (auto-restart)` and the
system instance shows `inactive (dead)` or `enabled`, you have dual-instance
collision.

## Fix
```bash
# 1. Stop and mask the user instance
systemctl --user stop <service>.service
systemctl --user mask <service>.service

# 2. Reload and start the system instance
sudo systemctl daemon-reload
sudo systemctl start <service>.service
```

Masking the user instance prevents it from contending. The system instance is
the canonical one.

## Pitfall
Do NOT just `stop` the user instance — it will respawn on its next trigger.
`mask` is required to prevent the collision permanently.
