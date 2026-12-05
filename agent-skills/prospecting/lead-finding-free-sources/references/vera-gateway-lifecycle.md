# Running Hermes Gateway Profiles Reliably

## The Problem
Hermes gateways started as bare background processes (`terminal(background=true)`) die when the parent SSH session disconnects or when another Hermes CLI session sends SIGTERM via `--replace` logic. The `~/.hermes/active_profile` sticky file causes gateways to run under the wrong profile.

## The Fix: Three-Pronged

### 1. Start with HERMES_HOME (not just HERMES_PROFILE)
The gateway reads its profile from `~/.hermes/active_profile` (a sticky file), NOT from the `HERMES_PROFILE` env var. To force the correct profile, set `HERMES_HOME` to the profile's directory:
```bash
export HERMES_HOME=/home/successbrian/.hermes/profiles/vera
export HERMES_PROFILE=vera
cd /home/successbrian/.hermes/profiles/vera
exec /home/successbrian/.hermes/hermes-agent/venv/bin/python -m hermes_cli.main gateway run --replace
```

### 2. Detach from Parent Session with setsid
Without `setsid` or `exec`, the gateway stays in your process group and receives SIGTERM/SIGHUP when your session ends:
```bash
setsid /home/successbrian/.hermes/hermes-agent/venv/bin/python -m hermes_cli.main gateway run --replace &
```

Or use `exec` in a background terminal call with workdir:
```
terminal(background=true, workdir=/home/successbrian/.hermes/profiles/vera, command="exec python -m hermes_cli.main gateway run --replace")
```

### 3. Crontab Watchdog (every 60 seconds)
System-level cron checks every minute and restarts the gateway if dead:
```
* * * * * /home/successbrian/.hermes/profiles/vera/bin/watchdog.sh
```

The watchdog script:
```bash
#!/usr/bin/env bash
if pgrep -f "HERMES_PROFILE=vera.*gateway run" > /dev/null 2>&1; then
  exit 0  # Alive
fi
# Dead — restart with proper HERMES_HOME
cd /home/successbrian/.hermes/profiles/vera
HERMES_HOME=$HOME/.hermes/profiles/vera nohup python -m hermes_cli.main gateway run --replace > logs/gateway.log 2>&1 &
```

### Why Not Systemd?
Systemd user services (`systemctl --user`) fail with "Failed to determine supplementary groups: Operation not permitted" (exit code 216/GROUP) in this environment. System-level systemd services work but the `--replace` flag creates child processes that confuse systemd's PID tracking.

## Common Failure Modes

### "Active profile: altair" when HERMES_PROFILE=vera
The gateway reads `~/.hermes/active_profile`, not the env var. Fix: set `HERMES_HOME` to the profile directory.

### Gateway dies after ~2 minutes
Check parent process: `ps -o pid,ppid,pgrp,session,cmd -p <PID>`. If PPID is your altair session (not 1 or a detached session), the parent's death will kill the child. Fix: use `setsid`.

### Two gateways running
The `--replace` flag kills PIDs it knows about, but stale PIDs from watchdog restarts may survive. Fix: kill all matching processes:
```bash
pgrep -f HERMES_PROFILE=vera | xargs kill
```
Then start clean.
