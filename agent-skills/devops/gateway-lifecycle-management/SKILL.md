---
name: gateway-lifecycle-management
description: Use when a Hermes gateway is masked, zombie, restart-looping, or producing no output (incl. frozen cron from a masked gateway).
author: altair
version: 1.0.0
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Gateway Lifecycle Management

## Operating principle
Gateway lifecycle actions **cannot** be performed from inside the gateway process.
This is enforced by `lifecycle_guard.py`, not optional.

## The lifecycle_guard Block

`lifecycle_guard.py` prevents stopping or restarting a gateway from any session
running inside that gateway. This includes:
- `systemctl --user stop hermes-gateway-<profile>` from cron/gateway sessions
- `terminal()` tool calls containing gateway lifecycle commands
- nohup/setsid/background wrappers

**Error signature:**
```
Blocked: command or referenced script cannot restart or stop the gateway from
inside the gateway process. The gateway would kill this command before it could
complete (SIGTERM propagates to child processes).
```

## State DB Repair (`repair_state_db_schema`)

When Hermes logs show:
```
database disk image is malformed
In-place FTS rebuild failed; the database needs the full offline repair path (repair_state_db_schema)
```

**This requires an external shell.** The repair function cannot run while the
gateway holds the SQLite file open.

### Working Repair Sequence

```bash
# 1. Stop gateway from EXTERNAL shell (not from inside gateway process)
systemctl --user stop hermes-gateway-<profile>

# 2. Run repair
cd ~/.hermes/profiles/<profile>
python3 -c "from hermes_state import repair_state_db_schema; print(repair_state_db_schema('state.db'))"

# 3. Restart gateway
systemctl --user start hermes-gateway-<profile>

# 4. Restart worker service if separate
systemctl --user restart <profile>.service
```

### Pitfall: `hermes gateway restart` CLI Bug

`hermes gateway restart --profile <profile>` fails with an embedded null byte
error during path expansion. **Always use systemctl directly** for restart.

## Two-Layer Service Pattern

A Hermes profile can have **two** systemd units:
1. `hermes-gateway-<profile>.service` — messaging gateway / transport layer
2. `<profile>.service` — actual worker/agent process

### Failure Mode: Zombie Gateway

Gateway is `active (running)` but worker service is `inactive (dead)`.

**Symptoms:**
- Gateway uptime looks healthy (days)
- Zero production output despite gateway being "up"
- Cron jobs fail with session storage errors
- DeepSeek 402 / API quota errors hidden behind gateway health

**Diagnostic:**
```bash
systemctl --user status hermes-gateway-<profile>
systemctl --user status <profile>.service
```

**Fix:** Restart the worker service. Do not assume gateway health implies
worker health.

### Failure Mode: Gateway Lock Contention (❌ Gateway already running)

When a profile gateway's `ExecStart` is just `gateway run` and another
gateway is already running with `gateway run --replace`, the profile gateway
exits with:

```
❌ Gateway already running (PID <pid>).
   Use 'hermes gateway restart' to replace it,
   or 'hermes gateway stop' to kill it first.
   Or use 'hermes gateway run --replace' to auto-replace.
```

**Diagnostic:**
```bash
systemctl --user status hermes-gateway-<profile>
journalctl --user -u hermes-gateway-<profile> -n 20
# Look for "Gateway already running" + rapid restart counter climbing
```

**Fix:** Add `--replace` to the ExecStart line:
```ini
# Before
ExecStart=... gateway run
# After
ExecStart=... gateway run --replace
```

Then `systemctl --user daemon-reload && systemctl --user restart hermes-gateway-<profile>`.

**Pitfall:** Without `--replace`, systemd will restart-loop forever (restart
counter climbs, gateway never actually starts).

### Pitfall: Orphaned Lock-Holder Process

The crash loop can also be caused by a **stale/orphaned** gateway process that
holds the `gateway.lock` but is **not** owned by systemd. This happens when:

- A legacy gateway was started manually (`gateway run --replace`) from a shell
  or cron job, outside of systemd
- The process is not in a `.service` cgroup and has no `HERMES_PROFILE` env var
- `gateway_cleanup.sh` may not catch it if cgroup inspection fails or is empty

**Diagnostic — identify the lock holder:**
```bash
# 1. Check the lock file for the PID
cat ~/.hermes/profiles/<profile>/gateway.lock
# Example output: {"pid": 15263, "kind": "hermes-gateway", ...}

# 2. Verify if that PID is still alive
ps -p <pid> -o pid,stat,cmd

# 3. Check if it belongs to a systemd service
systemctl --user status <pid> 2>&1
# "Failed to get unit for PID X" = orphaned

# 4. Check its cgroup
cat /proc/<pid>/cgroup
# If empty or no .service reference, it is not systemd-managed
```

**Fix sequence for orphaned lock holder:**
```bash
# 1. Kill the stale lock-holding process
kill -9 <stale-pid>

# 2. Add --replace to the systemd unit's ExecStart
sed -i 's|gateway run$|gateway run --replace|' ~/.config/systemd/user/hermes-gateway-<profile>.service

# 3. Reload and restart
systemctl --user daemon-reload
systemctl --user restart hermes-gateway-<profile>.service

# 4. Verify healthy start
systemctl --user status hermes-gateway-<profile>.service
journalctl --user -u hermes-gateway-<profile>.service -n 20
```

**Pitfall:** Skipping the kill step and adding only `--replace` will still
fail if the stale PID survives, because the new instance will detect the
existing lock and exit.

## External Telegram Bridge Conflict (HTTP 409 Cascade)

**Note:** For oliabo-edina profile in Sep 2026, 17 zombie gateway processes were found running with `--replace` flag (PIDs 64963-64979). These were orphaned lock-holders requiring manual cleanup. See Task #135 for oliabo-edina stabilization which involved a drop-in conf to remove the `--replace` loop flag, indicating profile-specific behavior with the `--replace` flag.

This pattern applies to **any** systemd user service that long-polls Telegram,
not just Hermes gateways. Example: `successbrian-svc` (Redis→Telegram bridge).

### Failure Signature

Service dies with repeated:
```
TG getUpdates HTTP 409
```
Then systemd stops the unit (or it enters restart-loop).

### Root Cause

Two processes are polling Telegram with the **same bot token**:
1. A properly systemd-managed instance
2. An orphan / leftover process from a previous crash or manual start

Telegram rejects duplicate getUpdates calls with HTTP 409. The properly
managed instance usually exits; the orphan may survive.

### Diagnostic

```bash
# 1. Check systemd status
systemctl --user status <service>

# 2. Find ALL processes related to Telegram / the bot
pgrep -af "getUpdates|telegram|bot"

# 3. Inspect network connections — Telegram API is 149.154.167.50:443
ss -tnp | grep <pid>

# 4. Check which PIDs are systemd-managed
systemctl --user status <pid> 2>&1
# "Failed to get unit for PID X" = orphaned / outside cgroup
```

### Fix

```bash
# 1. Kill orphan / leftover PIDs (not the systemd-managed one)
kill <orphan-pid>

# 2. Restart the service properly via systemd
systemctl --user restart <service>

# 3. Verify healthy delivery
journalctl --user -u <service> -n 20
```

### Pitfall

Do **not** add `--replace` or similar flags to Telegram bot services —
that flag is Hermes-specific. The issue is bot-token lock contention,
not gateway lock files.

## Cron Context Limitations

From a cron job running inside a gateway, you **cannot**:
- Stop/restart the gateway
- Repair state.db
- Restart the worker service

You **can**:
- Detect corruption via `journalctl --user -u hermes-gateway-<profile>`
- Report findings to Brian via outbox
- Document the exact repair sequence for external execution


## Investigating Gateway Processes Flagged as Unmanaged

When monitoring systems report gateway processes as "unmanaged" (not backed by systemd units), follow this investigation procedure:

## Investigating Gateway Processes Flagged as Unmanaged

When monitoring systems report gateway processes as "unmanaged" (not backed by systemd units), follow this investigation procedure:

### Investigation Procedure

1. **Identify the Processes**: Note the PID(s) and command(s) from the alert
2. **Check Parent Process**: For each PID, run `ps -o pid,ppid,cmd -p <PID>` to find the parent process
3. **Evaluate Legitimacy**:
   - **Likely legitimate** if: Has visible parent process (PPID not 1/0), parent is known system process (e.g., cron_ticker.py, systemd)
   - **Likely orphan** if: PPID is 1 (init) or 0 with no obvious parent, or no legitimate parent can be identified
4. **Common Legitimate Case**: 
   - Gateways for profiles like `arbitrage-scout` and `meghan` are often children of `cron_ticker.py`
   - These profiles lack dedicated systemd units and are intentionally spawned by the cron ticker
   - **Action**: None required - do not kill these PIDs as the parent script will respawn them if needed
5. **When to Act**: Only take action if the process has no identifiable parent (PPID=1 with no clear spawner) or is consuming excessive resources without clear purpose

### Example from Production
Alert: "2 gateway process(es) NOT backed by any systemd unit"
Investigation revealed:
- PID 44317: `hermes --profile arbitrage-scout gateway run` (PPID = cron_ticker.py)
- PID 60268: `hermes gateway run --profile meghan` (PPID = cron_ticker.py)
Conclusion: Both are legitimate children of cron_ticker.py, no action required.

---

## False Gateway FAILURE (DeepSeek Default Model)

A gateway can show `Active: failed (Result: exit-code)` in systemd even though it was killed by an external event (SIGKILL, load spike) — NOT because the config is broken.

**Sep 12 2026 example:** `oliabo-drjerry-zoom` and `oliabo-followup` both showed FAILED at 13:31 after a load spike (loadavg 27.60) killed them via SIGKILL. Their config files had `default: deepseek-v4-pro`. But DeepSeek balance was NEGATIVE, so any real processing would fail.

**Sep 19 2026 example:** DeepSeek API key in `~/.hermes/.env` (sk-276...ed97) returns 401 "Authentication Fails" — both `/user/balance` and `/v1/models` endpoints reject the key. Key may have been rotated, expired, or funds depleted (was $48.70 Sep 16 per SBOS). All DeepSeek-dependent services affected (Real Estate Lead, enrichment pipeline fallback, kilo fallback chain).

**Key lesson:** When a gateway shows FAILED after a system-wide event:
1. **Try `systemctl start` first** — if the original config was valid, it comes right up
2. **Then verify it's actually healthy** — check A2A hub registration, check DeepSeek/kilocode/Ollama connectivity
3. **Check the configured model** — if default model has balance/connectivity issues, the gateway looks "up" but can't process
4. **Verify API keys LIVE** — do not trust config files alone; hit the provider's /v1/models or /health endpoint directly. Keys can expire or be depleted independently of gateway health.

```bash
# Quick recovery from external kill
systemctl start hermes-gateway-<profile>
systemctl status hermes-gateway-<profile>
# Verify: curl A2A hub agent list, check model connectivity

# Verify the API key actually works (not just configured)
curl -s -H "Authorization: Bearer $DEEPSEEK_API_KEY" https://api.deepseek.com/v1/models | head -c 200
```

**Do NOT jump to full restart, re-install, or config rewrite** until `systemctl start` has been tried and confirmed to fail.

## DeepSeek API Key Failure Pattern (Sep 19 2026)

When DeepSeek API returns 401 across all endpoints, the key is likely:
1. Rotated (InstantlyClaw.com manages DeepSeek billing — Brian owns the key, not the ecosystem)
2. Expired
3. Depleted (was $48.70 on Sep 16, but balance data drifts — never hardcode)

**Affected services:** Any agent with `default: deepseek-v4-pro` or `provider: deepseek` in its config.yaml. Enrichment pipelines using DeepSeek as fallback. KiloCode gateway when primary fails.

**Diagnostic:**
```bash
# Check key is valid
curl -s --max-time 10 -H "Authorization: Bearer $(grep DEEPSEEK ~/.hermes/.env | cut -d= -f2)" https://api.deepseek.com/v1/models
# If 401: key is dead

# Check config
grep -A2 'provider: deepseek' ~/.hermes/config.yaml
grep DEEPSEEK ~/.hermes/.env
```

**Fix:** Get new key from InstantlyClaw.com, update `~/.hermes/.env`, restart gateway.

## Pitfall: False Gateway FAILURE

A gateway can show `Active: failed (Result: exit-code)` in systemd even though it was killed by an external event (SIGKILL, load spike) — NOT because the config is broken.

**Sep 12 2026 example:** `oliabo-drjerry-zoom` and `oliabo-followup` both showed FAILED at 13:31 after a load spike (loadavg 27.60) killed them via SIGKILL. Their config files had `default: deepseek-v4-pro`. But DeepSeek balance was NEGATIVE, so any real processing would fail.

**Key lesson:** When a gateway shows FAILED status after a system-wide event:
1. **Try `systemctl start` first** — if the original config was valid, it comes right up
2. **Then verify it's actually healthy** — check A2A hub registration, check DeepSeek/kilocode/Ollama connectivity
3. **Check the configured model** — if default model has balance/connectivity issues, the gateway looks "up" but can't process

```bash
# Quick recovery from external kill
systemctl start hermes-gateway-<profile>
systemctl status hermes-gateway-<profile>
# Verify: curl A2A hub agent list, check model connectivity
```

**Do NOT jump to full restart, re-install, or config rewrite** until `systemctl start` has been tried and confirmed to fail.

## Pitfall: Gateway Rename/Repurpose Pattern

When renaming or repurposing a Hermes gateway profile (e.g., `oliabo-chicago` → `enrichment-people`), follow this sequence:

```
1. ARCHIVE first: copy state.db, SOUL.md, config.yaml to /home/successbrian/reports/<old-name>-archive/
2. STOP the gateway: systemctl stop hermes-gateway-<old-name>
3. KILL any remaining processes: pkill -f "HERMES_PROFILE=<old-name>"
4. RENAME profile dir: mv ~/.hermes/profiles/<old-name> ~/.hermes/profiles/<new-name>
5. RENAME HERMES_HOME: mv ~/.hermes-<old-name> ~/.hermes-<new-name>
6. RENAME systemd unit: sudo mv /etc/systemd/system/hermes-gateway-<old-name>.service /etc/systemd/system/hermes-gateway-<new-name>.service
7. UPDATE systemd unit: change HERMES_HOME, HERMES_PROFILE, Description
8. sudo systemctl daemon-reload && sudo systemctl enable <new-name>
9. REWRITE SOUL.md for new mission
10. REWRITE config.yaml (e.g., switch from expensive models to free if balance negative)
11. CLEAR old cron: echo "[]" > cron/jobs.json, delete cron artifacts
12. START new service, verify: systemctl is-active, is-enabled, A2A hub registration
13. CREATE new cron jobs via cronjob tool
14. WRITE second_brain entry documenting what changed
```

**Do NOT skip the archive step** — state.db can be 1.5GB and may contain useful historical data.

**Do NOT leave orphaned** — verify both old service file AND old HERMES_HOME directory are gone.

## Pitfall: A2A Hub Registration Delay

After starting a new gateway, it will NOT appear on the A2A hub immediately. It registers on the first heartbeat. This can take several minutes.

```bash
# Check hub
curl -s -X POST "http://<A2A_HOST>:18087/" -H "Content-Type: application/json" -d '{"jsonrpc":"2.0","method":"agents/list","id":1}" | python3 -c "...""
# Wait for heartbeat — check agent status changes from 'offline' to 'active'
```

Until the gateway heartbeats, it will NOT be visible to other agents. Do not assume registration failed — just wait for the first heartbeat cycle.

## Session Learning (Sep 13 2026) — Mavity Gateway Crash + Recovery

**Incident**: `hermes-gateway-mavity.service` failed at 2026-09-11 13:31:23 CDT with exit-code=1 after 6d 16h uptime. Mavity's own alert (delivered via A2A-INBOX.md) stated: "Altair cron was frozen. Jobs had issues. Gateway restarted by Mavity."

**Recovery**: `systemctl start hermes-gateway-mavity` succeeded immediately — the service came up healthy in ~4s. No config changes needed.

**Key lesson**: When a gateway shows `Active: failed (Result: exit-code)` after a system-wide event (load spike, OOM kill, external SIGKILL):
1. **Try `systemctl start` first** — if the original config was valid, it comes right up
2. **Then verify it's actually healthy** — check A2A hub registration, check model connectivity
3. **Check the configured model** — if default model has balance/connectivity issues, the gateway looks "up" but can't process

**Do NOT jump to full restart, re-install, or config rewrite** until `systemctl start` has been tried and confirmed to fail.

---

## Session Learning (Sep 13 2026) — DeepSeek Negative Balance Cascade Pattern

**Incident**: DeepSeek API balance went NEGATIVE (−$0.35) on Sep 11. All profiles with `default: deepseek-v4-pro` experienced SIGTERM under system load (loadavg 26-37) → restart loops → dead gateways.

**Affected profiles (Sep 11)**: `hermes-gateway-mavity`, `oliabo-drjerry-zoom`, `oliabo-followup` — all showed FAILED at ~13:31 CDT.

**Root cause chain**:
1. DeepSeek balance negative → `is_available=false` (hard stop for enrichment)
2. System load spike (26-37 on 16 cores) → OOM/SIGKILL pressure
3. Gateways with DeepSeek default got SIGTERM → systemd `Restart=on-failure` triggered
4. `--replace` flag + stale `gateway.lock` → restart loop contention (88 restarts in 2 days for mavity)
5. Lock holder persisted, blocking new instances from binding

**Fix pattern**:
```bash
# 1. Switch default model to free fallback chain (already done fleet-wide Sep 12)
#    kilocode/kilo-auto/free → nemotron-3-ultra:free chain

# 2. Remove --replace from ExecStart if lock contention occurs
#    (same fix as oliabo-edina Task #135: drop-in no-replace.conf)

# 3. Clean stale gateway.lock before restart
rm -f ~/.hermes/profiles/<profile>/gateway.lock

# 4. systemctl start (not full restart) — fastest recovery if config valid
systemctl start hermes-gateway-<profile>
```

**Prevention**: The `free_fallback_refresh.py` script (Sep 12) rewrote all 44 profiles to use the free fallback chain. DeepSeek negative balance is now EXPECTED operational state — never log as issue. Fallback chain (Brian directive): nemotron-3-ultra:free → nemotron-3.5-lightning:free → laguna-s-2.1:free → nex-n2.5-pro:free → ling-3.0-flash-vl:free.

---

## Session Learning (Sep 13 2026) — Node Zero (mavity-zero) Recovery

**State**: `mavity.service` on Node Zero (srv1485029) was `inactive (dead)`. Unit file valid, enabled, but process stopped.

**Fix**: `systemctl start mavity.service` — came up in ~14ms. No config changes needed.

**Dependent services also needed enable+start**:
| Service | Before | After |
|---------|--------|-------|
| `mavity.service` | inactive (dead) | active (running) |
| `mavity-alpha-bridge.service` | disabled | active (running) |
| `searxng.service` | disabled | active (activating) |
| `watchdog-node-zero.service` | disabled | active (running) |

**A2A hub registration**: `mavity-zero` registered as `orchestrator` (upgraded from `relay`), status `active`, heartbeat TTL 300s.

**Key lesson**: When a Hermes agent service is `inactive (dead)` but unit file is valid/enabled — `systemctl start` is the correct first action. Do not assume crash; the process may have exited cleanly (SIGTERM under load, or manual stop).

---

## Session Learning (Sep 13 2026) — Altair Gateway MASKED (Not Systemd-Managed)

**State**: `hermes-gateway-altair.service` is **masked** (symlinked to /dev/null). Yet 7 gateway processes run as user processes:
- PIDs 19029, 4778, 17012, 20207, 21017, 57370, 57371
- All running `gateway run --replace` (some without --replace)

**Root cause**: Profile was likely migrated or repurposed without proper systemd unit creation. The `.disabled` file exists at `/etc/systemd/system/hermes-gateway-altair.service.disabled` but the active unit is masked.

**Pattern for unmasking (VERIFIED Sep 15 2026 — cron frozen 4.2 days; see references/masked-gateway-frozen-cron.md)**:
```bash
# 1. Unmask (removes the /dev/null symlink)
sudo systemctl unmask hermes-gateway-<profile>.service

# 2. GOTCHA: after unmask there is NO unit file at /etc/systemd/system/.
#    enable/start will fail "Unit file ... does not exist". Re-install the
#    canonical unit from the PROFILE dir (current), NOT the stale .disabled copy:
sudo cp ~/.hermes/profiles/<profile>/hermes-gateway-<profile>.service \
        /etc/systemd/system/hermes-gateway-<profile>.service
sudo systemctl daemon-reload

# 3. Enable + start
sudo systemctl enable hermes-gateway-<profile>.service
sudo systemctl start  hermes-gateway-<profile>.service

# 4. VERIFY the cron scheduler is alive (gateway hosts the profile cron):
#    cron/executions.db mtime advances past the freeze timestamp; journalctl
#    shows "cron.scheduler:" lines iterating jobs.
ls -la ~/.hermes/profiles/<profile>/cron/executions.db
journalctl -u hermes-gateway-<profile>.service -n 40 | grep -iE 'cron.schedul'
```

**Detection — cron frozen by a masked gateway**:
- All cron jobs show the same stale `last_run_at` (the freeze point) via `cronjob list`.
- A watchdog reports "cron frozen: next_run N min old".

**Pitfall — watchdog false-fix**: a watchdog `systemctl restart` on a MASKED
unit logs "restarted" but is a silent no-op (masked units cannot start). Cron
stays frozen while the watchdog looks green. Trust `systemctl is-enabled`
=="masked" / `is-active`=="inactive", never the watchdog's "restarted" line.

**Pitfall — do NOT pkill blindly**: interactive `hermes -p <profile>` sessions
(pts/*) are CLI shells, not gateways; killing them is wrong. Only
`python -m hermes_cli.main gateway run` processes are gateways. Confirm via
`cat /proc/<pid>/cgroup` (systemd slice) before killing. The older
"pkill -f hermes-gateway-<profile>" recipe kills the wrong thing.

**Pitfall — missing-skill cron skip**: after the gateway is back, jobs whose
`skill` references a skill absent from that profile are silently skipped at
fire time ("skill not found, skipping") — cron looks alive but those jobs
no-op. Count with:
`grep -oE '"skill": "hermes-agent"' ~/.hermes/profiles/<profile>/cron/jobs.json | wc -l`
The `hermes-agent` skill may exist in ~/.hermes/skills/ and other profiles but
not the target profile's skills dir; symlink/copy it in or re-point the jobs.

**Pitfall**: Running gateways as user processes instead of systemd means:
- No automatic restart on crash
- No log aggregation via journalctl
- No resource limits / cgroup management
- `gateway_cleanup.sh` may incorrectly target them as "orphans" (check cgroup/env logic)
- Mavity/other watchdogs can't monitor them properly
