# Unmanaged Gateway Process Detection & Verification

Recurring finding from the huddle-management-system scanner: a request titled
"Unmanaged gateway processes" that lists 3 PIDs, when only 2 are genuine orphans.
Use this to triage before acting — do NOT kill PIDs blindly (a parent script may
respawn them).

## The two-layer systemd reality (pitfall #8)
There are TWO legitimate systemd layers running the same gateway fleet:
- **System-level** units: `/etc/systemd/system/hermes-gateway-*.service` (~27 units),
  `ExecStart=... gateway run --replace`, profile inferred from unit name.
- **User-level** units: `~/.config/systemd/user/hermes-gateway-*.service` (~12 units),
  `ExecStart=... --profile <name> gateway run`. This is the layer actually serving
  the ~16 registered A2A agents.

Both are `Restart=always`, so killing a stray child does nothing — it auto-respawns.
A gateway process is only "unmanaged" if it is NOT the MainPID of ANY unit at EITHER
layer.

## Genuine orphans (known, recurring)
These are fire-and-forget children of `cron_ticker.py` (a `--user` cron ticker), with
no systemd unit at either layer:
- `--profile arbitrage-scout gateway run` (no unit)
- `gateway run --profile meghan` (no unit)

Both share PPID = the `cron_ticker.py` process (itself a child of PID 1825 = the
systemd `--user` manager). Verify with:
```bash
ps -o pid,ppid,cmd -p <PID>          # confirm PPID chain leads to cron_ticker.py
ps -o pid,ppid,cmd -p <PPID>         # confirm parent is cron_ticker.py
```

## Transient false positive: the bare `hermes-gateway.service` PID
The scanner regex `hermes-gateway(?:-[a-z0-9-]+)?\.service` matches the bare default
unit `hermes-gateway.service` (MainPID = `gateway run --replace`, no `--profile`).
If the scan lands within ~20 min of that unit's `--replace` restart
(`ActiveEnterTimestamp`), `systemctl show -p MainPID hermes-gateway` can return a
stale/0 value while the new child PID is live — so it gets miscounted as unmanaged.
It self-corrects minutes later; do NOT treat it as a new orphan.

Confirm the bare unit resolves correctly:
```bash
systemctl show -p MainPID -p ActiveEnterTimestamp hermes-gateway
```

## Definitive recompute (replicate the scanner's own logic)
Run `scripts/verify_unmanaged_gateways.py` (in huddle-management-system/scripts/), or
inline:
```bash
python3 - <<'EOF'
import subprocess, re
ps_r = subprocess.run(["ps","-eo","pid,cmd"], capture_output=True, text=True)
gw = [int(l.split(None,1)[0]) for l in ps_r.stdout.splitlines()
      if "gateway run" in l and "grep" not in l and "shlex" not in l]
managed = set()
for cmd in (["systemctl","list-units","--all","--no-pager"],
            ["systemctl","--user","list-units","--all","--no-pager"]):
    units = subprocess.run(cmd, capture_output=True, text=True)
    for u in sorted(set(re.findall(r"hermes-gateway(?:-[a-z0-9-]+)?\.service", units.stdout))):
        mp = subprocess.run(["systemctl" if cmd[0]=="systemctl" else "systemctl",
                             *(["--user"] if cmd[0]!="systemctl" else []),
                             "show","-p","MainPID","--value",u],
                            capture_output=True, text=True)
        try:
            pid = int(mp.stdout.strip())
            if pid > 0: managed.add(pid)
        except ValueError: pass
print("UNMANAGED:", sorted(p for p in gw if p not in managed))
EOF
```

## Triage rule
- If the recompute returns 0 → scanner transient artifact, nothing to do.
- If it returns exactly the known orphans (arbitrage-scout, meghan) → known open item,
  no escalation; consolidate under systemd when time allows, do NOT kill blindly.
- If it returns anything ELSE (or a 3rd non-bare PID) → NEW orphan; check the parent
  process before killing (`ps -o pid,ppid,cmd -p <PID>`).
