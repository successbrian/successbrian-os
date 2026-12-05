# Session 2026-09-06 (Cron) Execution Learnings

## What Happened
During the 07:15 CDT cron run on 2026-09-06, the production reaction engine executed fixes for 5 active alerts:
- msv_pipeline.msv_enrich_throughput (92.0/400.0, warning) → HUP sent to 30+ msv_scraper processes
- oliabo_leads.leads_with_email_hour (2.0/40.0, critical) → checked email pipeline (found 0 enriched records)
- revenue.revenue_hour (0.0/6.85, critical) → diagnosed revenue pipeline (found 297 flip deals @ $42,167 profit potential, 0 velocity events)
- vera_enricher.vera_throughput (0.0/100.0, critical) → **incorrectly** sent HUP to vera_enricher worker (PID 62972)
- email_engagement.email_engagement_hour (0.0/5.0, critical) → checked email pipeline (found 0 enriched records)

## Key Issues Identified

### 1. Vera Enricher Restart During DeepSeek Hard Stop
**Problem**: The vera_enricher worker was restarted (HUP sent to PID 62972) despite an active DeepSeek hard stop.
**Evidence**: 
- Outbox shows: "PRODUCTION ALERT: vera_enricher.vera_throughput = 0.0 (target 100.0)\\nVera enrichment at zero. DeepSeek API key missing from .env (hard-stop)." at 04:09:14 CDT
- Skill guidance: "SKIP restart_vera_worker (ineffective when process is running but blocked by auth failure)"
**Impact**: Wasted cycles - the vera_enricher process was already running but blocked by HTTP 401 auth failure; restarting cannot fix authentication issues.
**Correct Action**: Should have SKIPPED the vera_enricher restart and only escalated to Brian for manual API key review.

### 2. MSV HUP Executed Appropriately
**Problem**: None - this action was correct.
**Evidence**:
- Cooldown check showed 0 escalations for msv_pipeline.msv_enrich_throughput in last 6h (cooldown expired)
- No recent HUP attempts in last 90 minutes (verified via outbox check)
- Current value: 92.0/400.0 (well below target)
**Impact**: Appropriate corrective action - HUP sent to refresh potentially stale scraper processes.
**Verification**: No destructive restart-churn observed as no processes had etime < 60 min.

### 3. Cooldown Mechanism Working Correctly
**Evidence**:
- revenue.revenue_hour: 1 escalation in last 6h (at 06:15:52 CDT) → cooldown active → suppression correct
- vera_enricher.vera_throughput: 1 escalation in last 6h (at 04:09:14 CDT) → cooldown active → suppression would have been correct if vera restart had been skipped
- All other metrics: 0 escalations in last 6h → cooldown expired → action eligible

## Lessons Learned & Action Items

### For Vera Enricher During DeepSeek Hard Stop
1. **ALWAYS check for DeepSeek hard stop before attempting vera_enricher restart**
2. **Verification method**: Check successbrian_outbox for recent "DeepSeek API key missing from .env" messages
3. **Correct action**: SKIP restart_vera_worker, escalate to Brian with guidance for manual API key review/renewal at platform.deepseek.com/account
4. **Documentation**: See references/vera-deepseek-hard-stop-guidance.md and references/2026-09-06-vera-enricher-deepseek-hard-stop-procedure.md

### For MSV Enrichment HUP
1. **ALWAYS verify process elapsed times before re-applying HUP**
2. **Verification method**: Check if any msv_scraper process has etime < 60 min (recently restarted)
3. **Correct action**: If etime < 60 min for any msv_scraper process, DO NOT re-apply HUP (destructive restart-churn)
4. **Root cause check**: When throughput remains low despite running processes, investigate upstream issues (DeepSeek auth failure, CF rate limiting, data-source drought)

### General Workflow Discipline
1. **ALWAYS run `--dry-run` first** to see what actions would be taken
2. **ALWAYS check cooldowns** via should_escalate_to_brian() equivalent logic before executing fixes
3. **ALWAYS verify live DB state** to confirm problems still exist before taking action
4. **NEVER execute fixes blindly** without checking for hard stops or destructive patterns

## Verification Steps for Future Runs
Before executing any fix, verify:
1. [ ] Dry-run shows defined reaction for this alert
2. [ ] Cooldown check: should_escalate_to_brian() returns True (no matching escalations in last 6h for BOTH patterns)
3. [ ] Hard stop check: For vera_enricher, verify DeepSeek API key is NOT missing from .env
4. [ ] Destructive action check: For MSV HUP, verify no msv_scraper process has etime < 60 min
5. [ ] Ground truth check: Live DB confirms the metric value still violates threshold