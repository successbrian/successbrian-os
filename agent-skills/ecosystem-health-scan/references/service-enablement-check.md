# Service Enablement Check (Sep 17 2026)

## The Pattern
A service can be `active (running)` but `disabled` — it will NOT restart after a reboot. Always check both states during health scans.

## Discovery Context
Sep 17 2026 :30 analysis found `meghan-alpha-kilocode.service` running (PID 56939, active since 00:55) but `systemctl is-enabled` returned `disabled`.

## Critical Constraint: Cron Cannot Enable Services
```bash
# This FAILS in cron (no user present for interactive auth):
systemctl enable meghan-alpha-kilocode.service
# Error: "Failed to enable unit: Interactive authentication required."
```

**Any service enablement/disablement must happen in a foreground session.** Cron jobs can only check state, never modify it.

## Check Protocol
For critical services (meghan-alpha, dealsdesk-agent, oliabo-lead, etc.), during every heartbeat:
```bash
systemctl is-active <service>    # Is it running NOW?
systemctl is-enabled <service>   # Will it restart after reboot?
```

If `active` + `disabled` → Flag as WARNING. Service needs manual re-enable in foreground session.
If `inactive` + `enabled` → Service is stopped but configured to restart. Investigate why it's down.
If `inactive` + `disabled` → Double failure. Highest priority.

## Known State (Sep 17 2026)
| Service | Active | Enabled | Risk |
|---------|--------|---------|------|
| meghan-alpha-kilocode | ✅ | ❌ Disabled | Won't survive reboot |
| dealsdesk-agent | ✅ | (check) | — |

## Fix (requires foreground session)
```bash
sudo systemctl enable meghan-alpha-kilocode.service
sudo systemctl is-enabled meghan-alpha-kilocode.service  # verify
```