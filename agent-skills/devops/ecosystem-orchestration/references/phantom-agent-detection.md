# Phantom Agent Detection — Gateway Processes for Missing/Deleted Profiles

## Pattern (Confirmed Aug 11, 2026; Re-confirmed Aug 16, 2026)

A **phantom agent** is a gateway process running with `--profile <name>` where the Hermes profile directory `~/.hermes/profiles/<name>/` does not exist. The process appears in `ps aux` but `hermes profile list` shows no such profile.

### Known Phantom Agents (Aug 2026)

| Agent | First Seen | Status | Resolution |
|-------|------------|--------|------------|
| `blog-specialist` | Aug 11 | Gateway running, no profile | Lead-capture wrote WPSync post directly (no specialist existed) |
| `systemeio-agent` | Aug 11 | Gateway running, no profile | Lead-capture upstream dep didn't exist |
| `trafficstreemz` | Aug 10 | Gateway PID 16449 (6+ days), no profile | **Deployed Aug 16** — profile created, A2A registered, heartbeat cron |

### Detection Commands

```bash
# 1. List all running gateway processes with their profiles
ps aux | grep "hermes_cli.main.*gateway" | grep -v grep | awk '{for(i=1;i<=NF;i++) if($i=="--profile") print $(i+1)}' | sort -u

# 2. Compare to actual profile directories
ls ~/.hermes/profiles/

# 3. Find phantoms (running but no profile dir)
for profile in $(ps aux | grep "hermes_cli.main.*gateway" | grep -v grep | grep -oP '(?<=--profile )\S+'); do
  if [[ ! -d ~/.hermes/profiles/"$profile" ]]; then
    echo "PHANTOM: $profile"
  fi
done

# 4. Quick one-liner
comm -23 <(ps aux | grep "hermes_cli.main.*gateway" | grep -v grep | grep -oP '(?<=--profile )\S+' | sort -u) <(ls ~/.hermes/profiles/)
```

### Verification Checklist

For any agent name found in gateway processes:
- [ ] Profile directory exists: `ls ~/.hermes/profiles/<name>/`
- [ ] Profile listed in `hermes profile list`
- [ ] A2A registered: `curl .../agents/list | jq '.result.agents.<name>'`
- [ ] SOUL.md exists: `ls ~/.hermes/profiles/<name>/SOUL.md`
- [ ] Config.yaml valid: `cat ~/.hermes/profiles/<name>/config.yaml`

### Kill Procedure

```bash
# 1. Find PID
ps aux | grep "hermes_cli.main.*--profile <phantom-name>" | grep -v grep | awk '{print $2}'

# 2. Kill process
kill -9 <PID>

# 3. If profile SHOULD exist (planned agent):
#    - Run full deployment: hermes profile create, config, SOUL.md, DB tables, .env, gateway install/start, A2A register, heartbeat cron
#    - See hermes-profile-management/references/trafficstreemz-deployment.md for template

# 4. If profile was deleted/intentionally removed:
#    - No further action needed
```

### Root Cause

Gateway processes started with `--profile <name>` do NOT validate that the profile directory exists. They start with default/fallback configuration and run indefinitely. The `--replace` flag only replaces other gateway processes, it doesn't validate the profile.

### Variant: Default-Profile Gateway Swarm (no `--profile` flag) — Aug 18, 2026

A different failure mode: `gateway run --replace` processes with NO `--profile` flag at all (they run the DEFAULT profile) spawning in a swarm. Observed ~25 such processes at once, plus one pegged at 80% CPU. These are invisible to the `--profile`-grep detection commands above — they carry no profile name to match.

```bash
# Gateways running with NO --profile flag (default-profile swarm)
ps aux | grep "hermes_cli.main.*gateway run" | grep -v grep | grep -v -- "--profile"
```

Triage: `--replace` replaces the gateway lock but does NOT dedupe default-profile processes — fleet restart waves (Mavity watchdog, cron, auto-restarts) accumulate them. One at 80% CPU is a runaway, not just a duplicate: kill by PID, then confirm the surviving gateway count matches the expected number of named profiles.

### Prevention

- Always run `hermes profile list` before assuming an agent is deployed
- Add phantom detection to daily health checks (ecosystem-orchestration skill)
- When creating a new agent, complete ALL steps including A2A registration + heartbeat cron before considering it "deployed"