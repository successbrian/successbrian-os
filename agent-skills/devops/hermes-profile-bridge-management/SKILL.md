---
name: hermes-profile-bridge-management
category: devops
description: Use when bridge script not sending outbox messages.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Hermes Profile Bridge Management

## Trigger
Use when a Hermes profile's bridge script (e.g., `meghan_intel_bridge.py`) is not running and messages are not being sent to the successbrian_outbox, or when you notice a gap in expected outbox messages from a specific profile agent.

## Steps
1. **Locate the bridge script**
   - Common locations: `/home/successbrian/scripts/<profile>_intel_bridge.py` or within the profile's directory.
   - Example: `find /home/successbrian -name "*_intel_bridge.py" 2>/dev/null`

2. **Verify the script is executable and functional**
   - Run the script manually to see if it processes and inserts messages:
     ```bash
     python3 /path/to/script.py
     ```
   - Check for output indicating success (e.g., "Bridged X decisions to outbox").

3. **Check the successbrian_outbox for recent messages from the agent**
   - Query the database (usually `ecosystem_central.public.successbrian_outbox`) for the agent name and recent timestamps:
     ```sql
     SELECT count(*), max(created_at) FROM public.successbrian_outbox WHERE agent='<agent_name>' AND created_at >= NOW() - INTERVAL '1 hour';
     ```

4. **Investigate the scheduling mechanism**
   - Determine how the bridge script is supposed to be run:
     - Check the profile's cron directory: `~/.hermes/profiles/<profile>/cron/`
     - Look for systemd timers/services: `systemctl list-timers | grep -i <profile>`
     - Check Hermes cron jobs (if managed via the altair profile's `cron/jobs.json`).
   - If the scheduling mechanism is missing or disabled, restore it according to the profile's documentation or re-enable the existing job.

5. **Verify the fix**
   - After restoring the schedule, wait for the next run or trigger it manually.
   - Confirm new outbox messages appear from the agent.

## Pitfalls
- **Do not modify another profile's cron or scheduler without explicit direction.** First, check if the profile has its own scheduling mechanism (cron, systemd, Hermes cron job) before altering anything.
- **Avoid assuming the script is broken.** Often the issue is the scheduler not running the script, not the script itself.
- **Do not ignore the outbox as a verification tool.** Always check the successbrian_outbox to confirm message delivery.

## References
- See `references/meghan_telegram_bridge_fix.md` for a concrete example of diagnosing and fixing the Meghan→Telegram bridge.

## Related Skills
- `hermes-profile-management` (for general profile configuration)
- `ecosystem-orchestration` (for ecosystem-wide agent check-ins)
- `monitoring` (for pipeline and health checks)