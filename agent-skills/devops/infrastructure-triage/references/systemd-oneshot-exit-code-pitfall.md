# Systemd Oneshot Services — Exit-Code vs State Reporting Pitfall

**Captured:** Aug 27 2026 (m sv-throughput-check.service hourly failure cascade)

## The problem

`Type=oneshot` systemd service treats ANY non-zero exit code as failure.
If the script's *whole purpose* is to report "is the pipeline behind?" and it returns:
- exit 0 → on track
- exit 1 → behind
- exit 2 → stalled

…then systemd will log it as failed every single time the pipeline is behind.
The snapshot data still gets written correctly to the DB, but the
`systemctl list-units --state=failed` list fills up with phantom alerts.
Auto-healers (Lyra etc.) will then spam restart notifications for a service
that is functioning correctly, masking real failures.

## Real-world reproduction (Aug 27 2026)

`/etc/systemd/system/msv-throughput-check.service` ran
`/home/unified_people_pipeline/scripts/check_msv_throughput.py`. The script
correctly wrote snapshots to `public.pipeline_throughput` with `on_track=false`
when behind, then returned exit 1. Every hour, on the :15 timer, the service
"failed" — even though the data was captured and `BEHIND — 740/h (target 2708/h)`
was logged to the journal correctly. `reset-failed` had to be run manually
each cycle.

## Three fix patterns — pick one

### 1. Wrap ExecStart with `|| true` (simplest)

```ini
[Service]
ExecStart=/usr/bin/python3 /path/to/script.py || true
```

The `|| true` collapses any non-zero exit to 0. Service always reports
"active (exited) / OK". Downstream consumers read state from the DB.

**Apply when:** You don't have a downstream unit (OnFailure= etc.) and just
want a clean `systemctl` log. State signaling moves entirely to the DB.

### 2. Decouple state from exit code (preferred for production)

Script ALWAYS exits 0. The state is written to a dedicated column
(`on_track`, `status`, etc.) and downstream readers interpret. The script's
purpose is **data collection**, not **state signaling**.

```python
def main():
    snapshot = take_snapshot()
    save_snapshot(snapshot)
    # on_track lives in the DB, not in the exit code
    sys.exit(0)
```

**Apply when:** Multiple consumers need to read the same state independently
or the snapshot data is more important than the alert signal.

### 3. OnFailure= to a separate notification unit (use sparingly)

```ini
[Service]
ExecStart=/usr/bin/python3 /path/to/script.py
# OnFailure=notify-slack.service
```

Reserve non-zero exit codes for situations where you actually want a failure
notification (a real broken script, a DB unreachable, a missing dependency).

**Apply when:** Non-zero exit genuinely means "something is wrong" — not
"the data shows the system is in a known-degraded state."

## After applying pattern 1 (the quick fix)

```bash
sudo systemctl daemon-reload
sudo systemctl reset-failed <service>.service
# Verify:
systemctl status <service>.service
# Should show: Active: inactive (dead) — clean state
# Will show: Active: active (exited) — clean state on next timer fire
```

## Detection heuristic

If you see a `Type=oneshot` service in `systemctl list-units --state=failed`
BUT:
- the journal shows the script ran to completion,
- data was written to the expected DB/table,
- and the only "error" is the exit code,

…then you have this bug. Don't restart the service — wrap the ExecStart.

## Other scripts on the fleet with the same shape (audit candidates)

When reviewing, search for: scripts that return 1/2 to encode state rather
than as actual errors. Common offenders:
- throughput checkers (msv, holehe, etc.)
- quota monitors
- freshness auditors
- budget reconcilers that distinguish "under budget" (exit 0) vs
  "over budget" (exit 1) but still complete the write.

For each, decide which of the three patterns fits and apply consistently.
