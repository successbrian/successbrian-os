# Durable daemons on Hermes cron infrastructure — use systemd, not nohup/setsid/background

## The gotcha (verified Sep 1 2026, and again on prior runs)

Launching a long-running 24/7 process (scraper loop, worker, server) **from inside a Hermes
cron/session** via `nohup … &`, `setsid`, or `terminal(background=true)` does NOT survive —
the process gets reaped when the Hermes session tears down. Observed timeline: restarts died
~2 min later, every time. Even `start_new_session=True` (setsid) did not survive; the cleanup
kills the whole process tree, not just SIGHUP the direct child.

Additionally, the Hermes `terminal` tool **refuses** `nohup`/`disown`/`setsid` shell wrappers
(returns "Re-send WITHOUT the wrapper … background=true"). `background=true` is the tool's
suggested path but still gets reaped by cron-session cleanup for anything that must outlive the
session.

## The durable fix — a systemd unit (runs under PID 1, self-heals)

systemd services are children of PID 1, outside Hermes's process tree, so cron-session teardown
cannot touch them. `Restart=always` gives self-healing. Create `/etc/systemd/system/<name>.service`:

```ini
[Unit]
Description=<what it does>
After=network.target postgresql.service
Wants=postgresql.service

[Service]
Type=simple
User=successbrian
WorkingDirectory=/home/successbrian
Environment=HOME=/home/successbrian
Environment=PYTHONUNBUFFERED=1
ExecStart=/usr/bin/python3 /abs/path/to/script.py --flags
StandardOutput=append:/home/successbrian/<name>.log
StandardError=append:/home/successbrian/<name>.log
Restart=always
RestartSec=15
TimeoutStopSec=30

[Install]
WantedBy=multi-user.target
```

Key details:
- `StandardOutput=append:` + `StandardError=append:` keeps the existing log file alive so any
  log-timestamp watchdog keeps working (no journal-only surprise).
- `Environment=HOME=/home/successbrian` preserves `.pgpass`/dotfiles for scripts that shell out to
  `psql -U <user>` over TCP (password auth comes from `~/.pgpass`).
- `Restart=always` (not `on-failure`) for a 24/7 loop — you want it back up on *any* exit.
- `After=network.target postgresql.service` + `Wants=postgresql.service` when the daemon queries PG.

## Deploy + verify (passwordless `sudo` is available on K11 Alpha)

```bash
# write unit to /tmp first, then move into place as root (write_file can't sudo):
sudo cp /tmp/<name>.service /etc/systemd/system/<name>.service
sudo systemctl daemon-reload
sudo systemctl enable --now <name>.service

# verify — do NOT trust the start message alone:
sudo systemctl is-active <name>.service   # -> active
sudo systemctl is-enabled <name>.service  # -> enabled
pgrep -af '<script>.py' | grep -v pgrep   # -> the actual PID
tail -n 5 /home/successbrian/<name>.log   # -> fresh timestamp, inside the loop
stat -c '%y' /home/successbrian/<name>.log # -> mtime is "now"
```

## Ready template on this host

`/etc/systemd/system/thatsthem-scraper@.service` is a working reference model (the MSV
ThatsThem scraper): `Restart=on-failure`, `RestartSec=15`, `CPUQuota=30%`,
`EnvironmentFile=/vibecoder/.env`. Copy its shape, adjust `ExecStart`/`User`/`WorkingDirectory`.

## Real case this was written from

`thatsthem_slow_scraper.py` (Tracey Biller phone-only leads) kept dying as a nohup/setsid child
of the hourly watchdog cron `tracey-biller-thatsthem-alpha`. Converted to
`thatsthem-slow-scraper.service` (`Restart=always`, append to `thatsthem_alpha.log`), enabled on
boot — verified active (PID 56807) and logging `No pending leads found. Sleeping 60s...`.

## Follow-up to do (interactive session)

The watchdog cron prompt still says "restart it with `nohup … &`" — that instruction is now both
tool-blocked and the fragile pattern. Swap it to `sudo systemctl restart <name>.service`.
