# Stale Systemd Artifact Cleanup — September 4, 2026

## Problem

During the enrichment service monitor run on September 4, 2026, `systemctl list-units --all 'vera*'` showed a confusing entry:

```
● vera-enricher.service  not-found  inactive  dead  vera-enricher.service
```

Meanwhile, the real service `vera_enricher.service` (underscore) was healthy — inactive by design (work-to-completion pattern) but correctly deployed.

## Root Cause

A legacy service name change from `vera-enricher` (hyphen) to `vera_enricher` (underscore) left orphaned systemd artifacts:

1. **Dangling symlink** in `/etc/systemd/system/multi-user.target.wants/vera-enricher.service` → pointing to `/etc/systemd/system/vera-enricher.service` (which doesn't exist)
2. **Empty drop-in directory** at `/etc/systemd/system/vera-enricher.service.d/`

These artifacts cause systemd to report a phantom `not-found inactive dead` unit, polluting monitoring output and potentially triggering false alerts in scripts that parse `systemctl list-units`.

## Cleanup Procedure

```bash
# 1. Remove empty drop-in directory
sudo rmdir /etc/systemd/system/vera-enricher.service.d/

# 2. Remove dangling wants symlink
sudo rm -f /etc/systemd/system/multi-user.target.wants/vera-enricher.service

# 3. Reload systemd daemon
sudo systemctl daemon-reload

# 4. Verify cleanup
systemctl list-units --all 'vera-enricher*'
# Should return empty (no units listed)
```

## Verification

After cleanup, `systemctl list-units --all 'vera*'` correctly shows only the real service:

```
vera_enricher.service  loaded  inactive  dead  Vera_Enricher - deterministic people_unified enrichment worker
```

No phantom `vera-enricher.service` entry remains.

## General Pattern

When a service unit file is renamed (e.g., hyphen → underscore, or any rename), old artifacts can persist in:

- `/etc/systemd/system/multi-user.target.wants/<old-name>.service` (enable symlink)
- `/etc/systemd/system/<old-name>.service.d/` (drop-in directory)
- `/etc/systemd/system/<old-name>.service` (old unit file, if not removed)

Always clean these up after a rename to prevent monitoring noise. Use `systemctl list-unit-files` and `systemctl list-units --all` to detect orphans.

## Related

- `enrichment_service_monitor_fix_sep2026.md` — the work-to-completion logic that makes `vera_enricher` correctly inactive
- `vera-enrichment-architecture.md` — canonical funnel and live worker location