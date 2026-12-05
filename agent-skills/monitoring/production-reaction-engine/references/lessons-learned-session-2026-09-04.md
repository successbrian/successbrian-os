# Lessons from production reaction engine run on 2026-09-04

## Session Overview
- Ran as scheduled cron job at approximately 02:30 CDT
- Dry-run showed "No active alerts to react to"
- Verified alert state matrix:
  * resolved=true, acknowledged=true: 805 (historical resolved alerts)
  * resolved=true, acknowledged=false: 5 (inconsistent state - resolved but not acknowledged)
  * resolved=false, acknowledged=true: 193 (acknowledged chronic issues awaiting underlying fix)
  * resolved=false, acknowledged=false: 0 (no new alerts requiring reaction)
- Confirmed personal_signups_hourly alert is acknowledged=true, resolved=false (historical alert from retirement date, not new issue)
- Correctly returned [SILENT] as no new actionable alerts requiring reaction

## Key Takeaways
1. **Always verify the full alert state matrix** when dry-run shows no active alerts, to distinguish between:
   - Truly healthy state (all alerts resolved)
   - Known chronic issues (acknowledged but unresolved - expected in this ecosystem)
   - New issues requiring action (unacknowledged alerts)
2. For **retired metrics** like personal_signups_hourly, expect to see acknowledged=true alerts from the retirement date; do not treat as new problems requiring escalation.
3. When **resolved=false, acknowledged=false=0**, the appropriate response for a cron job is `[SILENT]`, as the reaction engine has already acknowledged all existing alerts and marked them for tracking.
4. The **resolved=true, acknowledged=false** state (5 alerts in this session) indicates an inconsistent state that may warrant investigation, but does not require immediate reaction as the alerts are already marked resolved.