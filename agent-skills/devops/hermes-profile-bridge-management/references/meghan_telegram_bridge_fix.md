# Meghan→Telegram Bridge Fix (Session: 2026-08-28 :30 analysis)

## Symptom
- No outbox messages from agent='meghan' in the last 24h.
- Manual check of the meghan_intel_bridge.py script showed it was not running (no process found).

## Diagnosis
- The script `/home/successbrian/scripts/meghan_intel_bridge.py` exists and is executable.
- No cron job or systemd timer was found for this script in the usual locations (profile cron, systemd, altair cron).
- The Meghan profile (~/.hermes/profiles/meghan/) only contains an inbox directory, indicating it relies on an external scheduler.

## Fix
- Ran the bridge script manually:
  ```bash
  python3 /home/successbrian/scripts/meghan_intel_bridge.py
  ```
- Output: `[2026-08-28T14:50:52.453806+00:00] Bridged 10 Meghan decisions to outbox`
- Verified that 10 new outbox entries were created for agent='meghan' with recent timestamps and telegram_message_id set.

## Recommendation
- Investigate why the scheduling mechanism (likely a cron job or Hermes cron job) for the Meghan bridge is missing or disabled.
- Consider adding a monitoring alert for missing outbox messages from key profile agents.

## References
- This fix was performed during the :30 past the hour ecosystem analysis by Altair.