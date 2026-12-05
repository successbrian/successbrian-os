# Session 2026-09-06: Timing considerations and MSV HUP caution

## Key learnings from today's session

### Timing window for alert appearance
- Monitoring cron runs every 15 minutes with spotchecks at :15, :30, :45 past the hour
- New alerts can appear between when you run `--dry-run` and when you execute fixes
- **Always re-verify alert state and metric values immediately before executing any fix function**
- Example: At 19:47:10 CDT, dry-run showed 6 active alerts that had been fired by the :45 spotcheck
- These alerts were not present in the dry-run I executed just minutes before

### MSV HUP destructive restart-churn prevention
- Before executing `restart_msv_enrich()` or `restart_msv_lookup()`, **always verify process elapsed times**
- Check: `ps -p <pid> -o pid=,etime=` for each msv_scraper.py process
- If any process has `etime < 60 min`, the fix was recently applied — **do NOT re-apply**
- Reason: Supervisor kills HUP'd PIDs and immediately restarts them with new PIDs
- A subsequent fix attempt HUPs the NEW processes — creating destructive restart-churn
- Observed throughput regression: 24→7/hr after re-HUP when processes were <60 min old
- When throughput remains low despite running processes, root cause is upstream:
  - DeepSeek HTTP 401 auth failure
  - CF rate limiting  
  - Data-source drought
  - Not stale processes

### Actions taken today
1. Ran `production_reactions.py --dry-run` → saw 6 active alerts (fresh from monitoring :45 spotcheck)
2. Checked cooldown status and DeepSeek hard-stop (confirmed NEGATIVE balance)
3. Verified msv_scraper.py processes had ~31 minutes elapsed (safe for HUP)
4. Executed fix for `email_engagement.emails_sent_hour` (check_email_pipeline):
   - Found enriched pipeline records = 0 (problem persists)
   - Fix returned False
   - Alert acknowledged (no immediate escalation due to escalate_after_minutes=30)
5. Will re-check in 30 minutes if still failing

### References to session evidence
- Dry-run output showing 6 alerts at 19:47:10 CDT
- Process elapsed times showing 31+ minutes for msv_scraper.py
- Enriched pipeline count = 0 from people_unified.people.pipelines query
- Alert ID 1564 acknowledged at 19:51:02.4485 CDT