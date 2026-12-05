---
name: service-conflict-resolution
description: Resolve duplicate service instances causing API conflicts.
author: altair
version: 1.0.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Service Conflict Resolution

## Operating principle
When a service appears healthy in `systemctl status` but produces conflicts (HTTP 409, address-in-use, duplicate API polling), the first hypothesis is **duplicate instances** — not a bug in the service itself.

Check for multiple instances BEFORE debugging application logic.

## Decision tree

```
Service misbehaving but systemctl says "active (running)"
    │
    ├─► Check for duplicate instances
    │       systemctl list-units --type=service --state=running | grep <name>
    │       systemctl --user list-units --type=service --state=running | grep <name>
    │       pgrep -af <binary>
    │
    ├─► Found duplicates? → Kill the non-canonical instance
    │       Prefer system-level over user-level
    │       Verify: only one instance remains
    │
    └─► No duplicates? → Continue normal triage (logs, config, resources)
```

## systemd: system-level vs user-level conflict

**Pattern:** Same binary installed as both `/etc/systemd/system/<name>.service` and `~/.config/systemd/user/<name>.service`. Both can run simultaneously and conflict on network resources.

**Fix:**
```bash
# Stop the user-level instance (usually the newer, accidental spawn)
systemctl --user stop <name>

# Verify canonical instance still running
systemctl is-active <name>           # should be 'active'
systemctl --user is-active <name>    # should be 'inactive'
```

**Prevention:**
```bash
# Audit for duplicate unit files
systemctl list-unit-files | grep <name>

# Disable and remove the redundant unit file
systemctl --user disable <name>
rm ~/.config/systemd/user/<name>.service
```

## Pitfalls

- **`pkill -f` self-matches:** `pkill -9 -f 'pattern'` matches your own shell. Use `pkill -9 -x <name>` for exact process name matching.
- **systemctl stop is not enough:** Some services (ollama, python apps with threads) survive SIGTERM. Verify with `pgrep -x <name>` after stopping.
- **User-level services respawn:** If a user-level service has `Restart=always`, stopping it once may not be enough — disable it permanently.

## Verify the fix

```bash
# Confirm single instance
pgrep -x <name> | wc -l    # should be 1
systemctl list-units --type=service --state=running | grep <name>  # should show one line
```

## Related references

- `infrastructure-triage/references/ollama-llama-server-zombie.md` — multi-unit respawn storms (related pattern)
- `infrastructure-triage/references/dual-service-instance-conflict.md` — detailed K11 successbrian-svc incident (2026-09-02)
