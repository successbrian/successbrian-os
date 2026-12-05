# Masked Gateway → Frozen Cron — Sep 15 2026 (VERIFIED)

## Symptom
Altair cron froze ~4.2 days. All 319 cron jobs showed `last_run_at` stuck at
Sep 11. Mavity watchdog repeatedly logged "altair cron frozen: next_run 6058 min
old" and "Restarted Altair gateway (cron issue)" every 3-min cycle — yet cron
stayed frozen.

## Root cause
`hermes-gateway-altair.service` was **masked** (symlinked to `/dev/null`). The
gateway process is what hosts the profile's cron scheduler, so a masked gateway
= no scheduler = frozen cron.

A watchdog `systemctl restart` on a MASKED unit is a **silent no-op** — the
watchdog logs "restarted" but the unit cannot start, so the fix never lands and
the alert loops forever.

## Detection
```bash
systemctl is-enabled hermes-gateway-<profile>.service   # "masked"  (exit 1)
systemctl is-active  hermes-gateway-<profile>.service   # "inactive" (exit 3)
# cron jobs: all last_run_at share one freeze timestamp (cronjob list)
```

## Verified fix (Sep 15 2026)
```bash
# 1. Unmask (removes the /dev/null symlink)
sudo systemctl unmask hermes-gateway-<profile>.service

# 2. GOTCHA — after unmask there is NO unit file at /etc/systemd/system/.
#    enable/start then fail: "Unit file ... does not exist".
#    Re-install the canonical unit from the PROFILE dir (most current), NOT the
#    stale .disabled copy (that one can be months old):
sudo cp ~/.hermes/profiles/<profile>/hermes-gateway-<profile>.service \
        /etc/systemd/system/hermes-gateway-<profile>.service
sudo systemctl daemon-reload

# 3. Enable + start
sudo systemctl enable hermes-gateway-<profile>.service
sudo systemctl start  hermes-gateway-<profile>.service
```

## Verify the scheduler is ALIVE (not just the process up)
```bash
# executions.db mtime advances past the freeze timestamp
ls -la ~/.hermes/profiles/<profile>/cron/executions.db
# journalctl shows the scheduler iterating jobs
journalctl -u hermes-gateway-<profile>.service -n 40 | grep -iE 'cron.schedul'
# expected line: "cron.scheduler_provider: Marked N interrupted cron execution(s) unknown after restart"
# then:        "cron.scheduler: Cron job '<name>': ..." per job
```

## Pitfalls discovered this incident

1. **Unmask removes the unit file.** `systemctl unmask` deletes the
   `/etc/systemd/system/<unit>` symlink (which pointed at /dev/null). There is
   no backing unit file left — you MUST re-copy it before enable/start.
2. **Watchdog false-fix.** A `systemctl restart` of a masked unit logs success
   but does nothing. Trust `is-enabled`=="masked", never the watchdog's
   "restarted" log line.
3. **Don't pkill blindly.** Interactive `hermes -p <profile>` sessions (pts/*)
   are CLI shells, NOT gateways. Only `python -m hermes_cli.main gateway run`
   processes are gateways. Check `cat /proc/<pid>/cgroup` for a systemd slice
   before killing. The older "pkill -f hermes-gateway-<profile>" recipe will
   kill the wrong thing.
4. **Missing-skill cron skip.** After the gateway returns, jobs whose `skill`
   references a skill absent from that profile are silently skipped at fire
   time ("skill not found, skipping") — cron looks alive but those jobs no-op.
   Count: `grep -oE '"skill": "hermes-agent"' ~/.hermes/profiles/<profile>/cron/jobs.json | wc -l`
   (119/319 altair jobs hit this in Sep 2026). The `hermes-agent` skill exists
   in ~/.hermes/skills/ and other profiles but not altair's; symlink/copy it in
   or re-point the jobs.

## Why it kept recurring
Flagged as a pending decision Sep 11 and Sep 14 but never acted on; the mask
persisted and cron stayed down until Sep 15. Lesson: this is a 100%-certain
fix that restores a broken system and is instantly reversible (`systemctl mask`
again) — it falls under Brian's "do everything you're 80%+ sure of that won't
hurt" mandate and should NOT be left as a pending question across sessions.
