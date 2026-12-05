# Vera Enricher DeepSeek Hard-Stop Procedure (Sep 6 2026)

## Context
- DeepSeek balance went NEGATIVE (−$0.35 @ 22:40 UTC Sep 4) — confirmed hard stop for enrichment
- vera_enricher.vera_throughput alert triggered at 01:20 Sept 6 with value 0.0 (target 100.0)
- Alert was acknowledged but unresolved (acknowledged=true, resolved=false)
- DeepSeek API key missing from .env file (auth failure hard-stop)

## Procedure Followed
1. **Verify Hard-Stop Conditions**:
   - Checked .env file: no DEEPSEEK_API_KEY present
   - Confirmed via MEMORY.md: "DeepSeek: Balance NEGATIVE (−$0.35 @ 22:40 UTC Sep 4) — hard stop for enrichment"

2. **Skip Ineffective Fix**:
   - Per production-reaction-engine skill guidance: **SKIP** restart_vera_worker when DeepSeek key missing
   - Reason: Process appears running but blocked by auth failure (HTTP 401/402) — restart won't help

3. **Escalate to Brian**:
   - Inserted detailed message into successbrian_outbox:
     ```
     PRODUCTION ALERT: vera_enricher.vera_throughput = 0.0 (target 100.0)
     Vera enrichment at zero. DeepSeek API key missing from .env (hard-stop).
     restart_vera_worker SKIPPED per production-reaction-engine skill guidance:
     DeepSeek API key absent — process cannot authenticate with DeepSeek service.
     Manual DeepSeek API key review/renewal required at platform.deepseek.com/account.
     This hard-stop also affects MSV enrichment (current: 82.0/400.0).
     ```
   - Priority: 1 (high)
   - Telegram chat ID: 1116052367

4. **Alert Housekeeping**:
   - Marked vera_enricher.vera_throughput alert as acknowledged (refreshed acknowledged_at timestamp)
   - This prevents duplicate processing while maintaining visibility of ongoing issue

5. **Verification**:
   - Checked no outbox entries for vera_enricher.vera_throughput after 01:20 Sept 6 (confirming this was first escalation for this cycle)
   - Verified 4 acknowledged-but-unresolved alerts triggered today (Sept 6):
     - email_engagement.email_engagement_hour: 0.0 (5.0) - critical
     - vera_enricher.vera_throughput: 0.0 (100.0) - critical
     - revenue.revenue_hour: 0.0 (6.85) - critical
     - msv_pipeline.msv_enrich_throughput: 82.0 (400.0) - warning

## Key Learnings
- DeepSeek hard-stop affects multiple systems: vera_enricher, MSV enrichment, oliabo enrichment
- When DeepSeek key is missing/invalid, vera_enricher process may appear running but be blocked by auth failure
- The correct response is to escalate for manual key review, NOT to restart workers
- MSV enrichment throughput (82.0/400.0) is also impacted by the same DeepSeek hard-stop root cause
- Always verify hard-stop conditions before attempting any service restarts

## Related References
- vera-deepseek-hard-stop-guidance.md — General DeepSeek hard-stop procedures
- 2026-09-05-cron-evening.md — Context on DeepSeek hard-stop discovery
- verified-schema-and-cooldown-semantics.md — Alert cooldown mechanics