# Sep 5 2026 — D-Bus Write Timeout & Monitor Run

**Session:** 2026-09-05 00:36 CDT (cron one-shot)  
**Script:** `enrichment-service-monitor` (user-owned skill)  
**Result:** Clean pass — 0 restarts, 36 active, 5 idle-by-design

---

## Key Findings

### 1. D-Bus Write Timeout (System Infrastructure Issue)
- **Symptom**: All `systemctl` **write operations** (`start`, `stop`, `restart`, `reset-failed`, `--no-block`, `pkexec`) timeout with `"Connection timed out"`
- **Read operations work**: `systemctl is-active`, `systemctl show`, `systemctl status`, `busctl get-property`, `busctl list`
- **systemd state**: `degraded` (per `systemctl is-system-running`), `NJobs=0` (no pending transactions)
- **D-Bus daemon**: Running (`@dbus-daemon --system`), responsive to introspection (`busctl list` works)
- **Impact**: Any automated service restart will fail with timeout. The monitor script's `restart_service()` cannot execute.
- **Root cause**: Unknown — possibly related to 4 stale failed session scopes (see below) or systemd/dbus internal state

### 2. Monitor Logic Correct — No False Positives
| Service | State | Pending Tasks | Classification |
|---------|-------|---------------|----------------|
| `vera_enricher.service` | inactive | 0 `vera_enrich` | **Idle by design** |
| `msv-firefox@5-8.service` | inactive | 0 `msv_scraper` | **Idle by design** |
| All others | active | various | Healthy |

- The `should_restart_service()` logic correctly:
  - Checks pending task count via `get_pending_tasks_for_service()`
  - Returns `False` for inactive + 0 pending = idle by design
  - Does NOT attempt restart on idle services

### 3. Stale Failed Session Scopes
- 4 User root sessions in `failed failed` state: `c13152`, `c14418`, `c14421`, `c14622`
- `loginctl list-sessions` does NOT show them — logind already removed
- `systemctl --failed` still lists them — systemd hasn't cleaned up
- `loginctl terminate-session` returns "No session known"
- **May block D-Bus write path** — systemd waiting on these scopes

### 4. Historical Context (Sep 4)
- Previous monitor runs (Sep 4 09:07, 09:22) attempted restarts on `vera_enricher` and `msv-firefox@5-8`
- All failed with "Connection timed out" on `systemctl stop` — same D-Bus write timeout
- Today's run: monitor correctly determined **no restarts needed** (idle by design), so no timeout encountered

---

## Patterns Documented

### dbus_write_timeout_blocks_restarts
- **Trigger**: `systemctl` write ops timeout, read ops work, `NJobs=0`
- **Effect**: Automated restart logic (monitor, production reactions, self-healing) cannot execute
- **Workaround**: None at script level — requires system-level fix (reboot, `systemctl daemon-reexec`, or systemd restart)
- **Detection**: Monitor logs show "Connection timed out" on stop/start; `systemctl is-system-running` returns `degraded`
- **Monitor behavior**: Correctly avoids restart attempts when services are idle-by-design (0 pending tasks)

### stale_failed_session_scopes_may_block_dbus
- **Pattern**: Failed User root session scopes persist in `systemctl --failed` after logind removed them
- **Potential impact**: Systemd write path blocked waiting on these scopes
- **Cleanup**: Requires D-Bus write to work (circular) or system reboot

---

## Action Items (for infrastructure, not monitor)

- [ ] Resolve D-Bus write timeout (reboot or `systemctl daemon-reexec` if write path recovers)
- [ ] Clean 4 stale `session-c*.scope` units once D-Bus write works
- [ ] Verify monitor restart capability post-fix by forcing a test restart on a non-critical service

---

## Cross-Reference
- `enrichment-service-monitor` script: `should_restart_service()` idle-by-design logic (lines 209-233)
- `references/sep04-2252-monitor-run.md` — previous clean run
- `enrichment-monitor-patterns` skill: `systemctl_timeout_during_restart`, `vera_enricher_inactive_by_design_handling`