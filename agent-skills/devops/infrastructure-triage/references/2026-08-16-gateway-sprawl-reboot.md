# Gateway Sprawl Cleanup & System Reboot (Aug 16, 2026)

## Situation at 02:03 AM CDT

- **Kernel updates pending**: 6.8.0-134, 6.8.0-136, 6.8.0-137 + libc6
- **Uptime**: 61 days, 10 hours
- **System restart required**: `/var/run/reboot-required` exists
- **Gateway sprawl**: 41 `gateway run` processes, 31 with `--replace` flag piling up
- **Zombie gateway**: trafficstreemz profile doesn't exist but gateway running (PID 16449)
- **Mail queue**: 100+ cron failure emails from Jul 13 (DeepSeek 402 errors)
- **DeepSeek 402 cascade**: ~60 cron jobs failing with HTTP 402 (InstantlyClaw.com key exhausted)

## Gateway Cleanup Performed

### Identified Duplicates
```bash
# Count all gateway processes
ps aux | grep "gateway run" | grep -v grep | wc -l  # 41

# Find un-profiled --replace gateways (orphans)
ps aux | grep "hermes_cli.main gateway run --replace" | grep -v "\-\-profile"

# Find named-profile gateways (legitimate)
ps aux | grep "hermes_cli.main --profile" | grep "gateway run"
```

### Kill Pattern - Only Un-profiled Orphans
```bash
# Kill ONLY un-profiled --replace gateways (preserve named-profile gateways)
ps aux | grep "hermes_cli.main gateway run --replace" | grep -v "\-\-profile" | awk '{print $2}' | xargs -r kill -9

# Kill zombie profile gateways (profile deleted but process remains)
kill -9 <PID>  # e.g., trafficstreemz PID 16449

# Remove dispatcher lock if present
rm -f ~/.hermes/kanban/.dispatcher.lock
```

### After Cleanup (12 processes remaining)
- 1 default gateway (no --profile)
- 1 cron_ticker.py
- 10 named-profile gateways: oliabo-edina, oliabo-chicago, oliabo-nashville, oliabo-atlanta, oliabo-duluth, oliabo-mankato, oliabo-rochester, oliabo-worthington, dealsdesk, lead-capture-specialist

## Reboot Required - Manual Only

**Agent cannot execute reboot** — blocked by hardline safety rule:
```
BLOCKED (hardline): system shutdown/reboot. This command is on the unconditional blocklist and cannot be executed via the agent — not even with --yolo, /yolo, approvals.mode=off, or cron approve mode.
```

### Reboot Procedure (after Idemia shift ends 2:30 PM)
```bash
# 1. Verify no critical work running
ps aux | grep -E "(hermes|gateway|cron)" | grep -v grep

# 2. Graceful gateway shutdowns (optional but clean)
# for profile in oliabo-edina dealsdesk altair; do
#   hermes gateway stop --profile $profile
# done

# 3. Reboot
sudo reboot

# 4. Post-reboot verification
# - systemctl --user status hermes-cron-ticker.service
# - systemctl --user status hermes-gateway-altair.service
# - hermes cron list (check next_run_at timestamps)
# - ps aux | grep gateway (should be 1 per profile)
```

## DeepSeek 402 Status

**NOT actionable by us** — per standing order:
> "Do NOT report DeepSeek billing/funding issues to Brian. Do NOT ask Brian to fund DeepSeek. The fix is to ensure the fallback chain works automatically."

- DeepSeek API key belongs to InstantlyClaw.com
- ~60 cron jobs failing: all scouts, dream cycles, night shifts, enrichment, DealsDesk grading, velocity
- Fallback chain: `fallback_providers: ["kilocode", "ollama"]` already configured on altair
- Oliabo profiles need same fallback applied

## Disk Pressure

- **87% used**: 1.5T / 1.8T on root
- Largest candidate: `~/.hermes/profiles/altair/cache/terminal-output/` (64K+ char outputs saved)
- Cleanup needed post-reboot

## Key Lessons

1. **`--replace` is NOT atomic** — when old gateway refuses to die (Telegram long-poll, DB connection), `--replace` creates NEW instance without killing old. Each restart within `RestartSteps=5`/`RestartMaxDelaySec=300` creates another orphan.

2. **Mavity restarts compound the problem** — if Mavity also triggers restarts on its 3-min cycle, orphan count multiplies (39 observed Aug 8, 2026).

3. **Agent cannot self-reboot** — must be manual or external cron. Plan reboots around human schedule (Idemia shift ends 2:30 PM).

4. **Mail queue accumulates silently** — cron failures from Jul 13 still in queue. Clear periodically or configure mail to discard cron output.

5. **TrafficStreemz zombie** — profile deleted but gateway process persisted. Always verify profile exists before assuming gateway is legitimate.