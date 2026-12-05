# Cron Job Pitfalls for Hermes Profile Gateways

When setting up cron jobs for a named Hermes profile, several issues routinely trip things up. This reference documents them so each new profile doesn't rediscover the same bugs.

## Password Not Available in Cron Environment

The cron job runs inside the Hermes gateway's sandbox. `psql` commands fail with `password authentication failed` because `PGPASSWORD` is not set in the subprocess environment.

**Fix:** The `.env` file in the profile directory is NOT sourced by the terminal tool for cron jobs. Instead:

1. Ensure `.pgpass` has a wildcard entry:
   `127.0.0.1:5432:*:memory_writer:Mem0ry_Wr1t3!2026`
2. OR set `PGPASSWORD` in the cron prompt instructions and tell the agent to pass it inline:
   `PGPASSWORD='***' psql -h 127.0.0.1 -U memory_writer -d ecosystem_central -c "..."`

The inline approach works because the password is part of the shell command string, not a separate env var that the sandbox might strip.

## execute_code Blocked in Cron Mode

The `approvals.cron_mode` setting in config.yaml controls whether `execute_code` (and `pending_approval` terminal commands) can run during cron jobs.

Default (if not set in profile config): `cron_mode: deny`
- `execute_code` returning `BLOCKED`
- curl commands to external URLs get `pending_approval` → denied

**Fix:** Set in the profile's config.yaml:
```yaml
approvals:
  mode: manual
  timeout: 60
  cron_mode: allow
```

This allows terminal commands to proceed without user approval during cron runs.

## Terminal Backend Not Configured

If the profile's config.yaml lacks a `terminal:` section, the terminal tool may default to an unavailable backend (e.g., Docker) and fail silently.

**Fix:** Add to config.yaml:
```yaml
terminal:
  backend: local
  timeout: 180
```

## Systemd Timeout Mismatch Kills Gateway

When running the gateway under systemd, the default `TimeoutStopSec=90` conflicts with the Hermes gateway's `drain_timeout=180s`. Systemd sends SIGTERM at shutdown, waits 90s, then SIGKILL — but the gateway expects 180s to drain. Result: the gateway is killed mid-drain, causing a crash/restart loop.

**Fix:** Add `TimeoutStopSec=240` to the systemd unit:
```ini
[Service]
...
TimeoutStopSec=240
Restart=always
RestartSec=15
```

This gives the gateway 240s to drain, well over its 180s requirement. The stale unit warning disappears.

## Skill Name Collisions

If the same skill name exists in multiple locations (e.g., `prospecting/social-vetting-free-tools` AND `research/prospect-research/references/social-vetting-free-tools.md`), `skill_view(name)` errors with "Ambiguous skill name". This happens when prospecting skills are copied between profiles and reference files land in unexpected locations.

**Fix:** After copying prospecting skills, remove any stale reference files that have the same name as skill directories:
```bash
find ~/.hermes/profiles/<profile>/skills -name "<skill-name>.md" -not -path "*/SKILL.md"
# If found, it's a reference file that should be renamed or removed
```

## Profile-Specific Gateway Required for Cron

Cron jobs in a named profile only fire when THAT profile has a running gateway. The main (altair) gateway does NOT fire other profiles' cron jobs. Each profile with cron jobs needs its own gateway daemon.

**Launch pattern:**
```bash
HERMES_PROFILE=<profile-name> \
  /home/successbrian/.hermes/hermes-agent/venv/bin/python \
  -m hermes_cli.main gateway run --replace
```

**Verify:**
```bash
cat /proc/<pid>/environ 2>/dev/null | tr '\0' '\n' | grep HERMES_PROFILE
```
