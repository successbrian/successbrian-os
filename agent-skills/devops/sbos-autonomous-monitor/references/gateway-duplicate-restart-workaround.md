# Gateway Duplicate Restart Pitfall — Hermes CLI --replace Bug

## Pitfall

The Hermes CLI `--replace` flag does **not** kill default-profile (no `--profile`) gateway processes.
When cron jobs invoke `hermes gateway run --replace` without `--profile`, each invocation spawns a new
orphaned gateway process (PPID=1). Named gateways (`--profile X`) are unaffected — `--replace` correctly
ensures 1 per profile.

### Impact (Aug 25 2026)
- 26 default gateway processes accumulated in ~2 hours
- Each ~125MB RSS → ~3.2GB wasted
- Load average spiked to 34.42 (from 11) before cleanup
- Process count: 38 total gateways (26 default + 12 named)

### Detection
```bash
# Count default (buggy) vs named (correct) gateways
ps aux | grep "gateway run" | grep -v grep | grep -v "\-\-profile" | wc -l  # default (buggy)
ps aux | grep "gateway run" | grep -v grep | grep "\-\-profile" | wc -l    # named (correct)

# Show PPID to identify orphans (PPID=1 = orphaned cron child)
ps -eo pid,ppid,etime,cmd | grep "gateway run" | grep -v grep
```

### Workaround (Applied)
Script: `/home/successbrian/scripts/gateway_cleanup.sh`
Cron: `*/2 * * * * /home/successbrian/scripts/gateway_cleanup.sh` (every 2 min, as root)

Kills ALL default-profile gateways (no `--profile`). Safe because the 12 named gateways
(one per profile, including `--profile altair`) already serve all profiles. Default gateways
are simply redundant.

```bash
#!/bin/bash
pids=$(ps aux | grep "gateway run" | grep -v grep | grep -v "\-\-profile" | awk '{print $2}' | tr '\n' ' ')
if [ -n "$pids" ]; then
  count=0
  for pid in $pids; do
    kill -9 "$pid" 2>/dev/null && count=$((count + 1))
  done
  echo "$(date '+%Y-%m-%d %H:%M:%S'): gateway-cleanup: killed $count default gateway(s)" >> /home/successbrian/logs/gateway-cleanup.log 2>&1
fi
```

### Long-Term Fix
Patch `hermes_cli/main.py` (or the gateway subcommand) so that `--replace` for the default profile
actually searches for and terminates existing `gateway run` processes without `--profile` before
spawning a new one. The current implementation likely matches on profile name only, and the default
profile has no name to match against.

## Related
- `cron-monitoring-reference` — see `references/2026-08-25-gateway-duplicate-replace-bug.md` for full write-up
