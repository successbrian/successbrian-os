# Escalate After Minutes > 0 Gap

## Issue
The production reaction engine has a known gap where alerts configured with `escalate_after_minutes > 0` in the reaction map do NOT trigger automatic escalation via `escalate_to_brian()`. Only alerts with `escalate_after_minutes = 0` are auto-escalated.

## Evidence from Session (Sep 6 2026)
- Multiple alerts showed `acknowledged = true AND resolved = false` in `production_alerts` table
- Outbox contained manual escalation entries with notes like:
  ```
  MANUAL ESCALATION: Cooldown CLEAR (last manual escalation 22h42m ago). 
  Inserted per workaround for escalate_after_minutes>0 gap.
  ```
- Reaction engine status messages indicated:
  ```
  REACTION ENGINE STATUS: Script ran check_email_pipeline() diagnostic → 0 enriched pipeline records (people.pipelines). 
  fix_worked=False. Alert acknowledged but NOT escalated — escalate_after_minutes=60 with no scheduling mechanism 
  (known gap: only escalate_after_minutes=0 triggers escalate_to_brian).
  ```

## Impact
Acknowledged-but-unresolved alerts accumulate and require manual intervention to escalate to Brian, defeating the purpose of automated escalation timers.

## Workflow Impact
1. Alert triggers and gets acknowledged by monitoring cron (every 15 min)
2. Alert remains unresolved (root cause not fixed)
3. After `escalate_after_minutes` passes, no auto-escalation occurs
4. Manual escalation required via outbox insertion as workaround
5. Without manual intervention, alert stays in acknowledged-but-unresolved state indefinitely

## Verification
Check for this gap with:
```sql
-- Find acknowledged-but-unresolved alerts that should have escalated
SELECT pa.pipeline_name, pa.metric_name, pa.escalate_after_minutes, 
       pa.triggered_at, pa.acknowledged_at
FROM production_alerts pa
WHERE pa.acknowledged = true 
  AND pa.resolved = false
  AND pa.escalate_after_minutes > 0
  AND (EXTRACT(EPOCH FROM (NOW() - pa.acknowledged_at))/60) > pa.escalate_after_minutes;
```

## References
- Outbox messages from Sep 6 2026 showing manual escalations
- Reaction engine status logs showing the gap notification
- Production alerts table showing acknowledged-but-unresolved state