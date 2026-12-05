# Service Enablement Check (2026-09-18)

## Pattern: Running but Disabled

`meghan-alpha-kilocode.service` was ACTIVE (running since Sep 17 00:55 CDT) but DISABLED — not boot-persistent. If K11 rebooted, Meghan would not restart automatically despite the process appearing healthy.

## Fix Applied

```bash
sudo systemctl enable meghan-alpha-kilocode.service
```

Created symlink: `/etc/systemd/system/multi-user.target.wants/meghan-alpha-kilocode.service → /etc/systemd/system/meghan-alpha-kilocode.service`

## Monitoring Checklist Add

When checking systemd services, verify BOTH states:
1. `systemctl is-active <service>` — is it running now?
2. `systemctl is-enabled <service>` — will it restart on boot?

A service that is `active` but `disabled` is a single-reboot-from-death situation. Flag it in :30 analysis.

## Related Services

- `meghan-alpha-kilocode.service` — Meghan Alpha CEO orchestrator (60s heartbeat). Port: none (background).
- `meghan-processor.service` — Meghan Processor, Tier 1 message ingestion.
- `successbrian-svc.service` — Redis→Telegram delivery + reply routing.
