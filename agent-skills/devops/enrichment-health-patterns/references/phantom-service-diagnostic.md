# Phantom Service Diagnostic

When `systemctl is-active <service>` returns "inactive," four distinct states can all produce that result:

1. **Truly dead** — service exists but is stopped. Needs restart if it should be running.
2. **Idle by design** — one-shot worker (e.g., vera_enricher) exited after completing its queue. Healthy. Check pending task count: 0 = OK, >0 = genuinely stuck.
3. **Phantom entry** — no systemd unit file exists at all. `systemctl is-active` returns "inactive" but `systemctl list-unit-files` shows "0 unit files." Stale references, not real services. Confirm: `systemctl list-unit-files <service> | tail -1`.
4. **Orphaned process** — service inactive in systemd but a process is still running outside systemd supervision (`pgrep -af '<name>'` finds a PID, typically PPID=1).

## Diagnostic Flow

When a service appears inactive:

```bash
# Step 1: Does the unit file exist?
systemctl list-unit-files <service> 2>&1 | tail -1
# "0 unit files listed" → phantom entry. Clean up references.

# Step 2: Is a process running outside systemd?
pgrep -af '<process_name>'
# If found → orphaned. Check pending tasks before deciding.

# Step 3: Are there pending tasks?
# (Query people.tasks for the service's task_type)
# 0 pending → idle by design, do NOT restart
# >0 pending → genuinely stuck, restart warranted
```

## Sep 18 2026 Example

`wildcard-worker@DD` and `wildcard-worker@EE` returned "inactive" from `systemctl is-active` but had **no unit files** (confirmed via `systemctl list-unit-files`). They were phantom entries — stale references, not real services. Not in enrichment_service_monitor.py SERVICES list either.

## Cross-Reference

`enrichment-monitor-patterns` has the `msv_worker_coverage_gap` pattern — a service can be missing from the monitor's SERVICES list and the monitor shows a clean run while the service stays down indefinitely. A clean monitor run does NOT prove all services are healthy — only that services IN the list are healthy.