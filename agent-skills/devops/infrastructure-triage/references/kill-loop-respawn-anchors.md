# Killing a Looping Process — Enumerate ALL Respawn Anchors First

A process loop is rarely anchored in one place. Killing the visible process (or its
systemd service) is often undone within minutes by a watchdog you didn't know about.
Before declaring a loop dead, enumerate EVERY anchor.

## The five anchors to check

1. `systemctl list-units --all | grep -i <name>` — multiple service variants may exist
   (e.g. `meghan-alpha.service` AND `meghan-alpha-kilocode.service`, one `Restart=always`).
2. `systemctl list-timers --all | grep -i <name>` — a timer fires a watchdog that respawns
   daemons (e.g. `pipeline-healthcheck.timer` → `pipeline_watchdog.py`, every 15 min).
3. `sudo crontab -l` AND `crontab -l` — root + user crons both count (a root cron can
   relaunch a `*_strategist.py` every hour).
4. READ the watchdog's source — it may `subprocess.run` a start script for the daemon
   you're killing; the respawn comes from the watchdog, not the daemon itself.
5. Check what else holds the underlying resource — a node app like AnythingLLM can keep an
   Ollama model loaded long after the loop's own processes are dead.

## Order that works

stop + disable services (kills the parent) → kill the process → remove cron lines →
NEUTER the watchdog (remove/comment the respawn block in its source) → verify.

## Verify with

```bash
ps aux | grep -iE "<name variants>" | grep -v grep   # no processes
systemctl list-timers --all | grep -i <name>          # no timers
sudo crontab -l | grep -i <name>                       # no cron lines
```

## Pitfall — Restart=always stuck in `activating auto-restart`

`systemctl stop` is authoritative and DOES kill it, but ALSO `disable` (else it returns on
boot). Use `stop` + `disable` in one command, then confirm `inactive`.

## Real case (Aug 19 2026)

Meghan's 60s CEO loop was anchored in FOUR places: `meghan-alpha.service`,
`meghan-alpha-kilocode.service` (auto-restarting), a root cron (`meghan_strategist.py`),
AND `pipeline_watchdog.py` which respawned `qwen25_only_daemon.py` every 15 min. Killing
the services + process + cron was not enough — the watchdog respawned the qwen daemon until
its respawn block was removed from the watchdog source. AnythingLLM separately held
`qwen2.5:7b` loaded even after all loop processes were dead.
