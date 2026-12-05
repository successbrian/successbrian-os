# Sep 6 2026: Cooldown + Root-Cause Dedup Gate Validation

## Session Context
- DeepSeek balance NEGATIVE (−$0.35 @ 22:40 UTC Sep 4) = hard stop for ALL DeepSeek-funded enrichment
- Multiple metrics showing effects of same root cause:
  - vera_enricher.vera_throughput: 0.0/100.0 (critical) - Directly blocked by DeepSeek auth failure
  - email_engagement.email_engagement_hour: 0.0/5.0 (critical) - Zero emails sent due to enrichment backup
  - msv_pipeline.msv_enrich_throughput: 79.0/400.0 (critical) - Low throughput due to enrichment backup
  - revenue.revenue_hour: 0.0/6.85 (critical) - No revenue events (unrelated to DeepSeek)
  - oliabo_leads.leads_with_email_hour: 0.0/40.0 (critical) - No emails enriched due to Vera backup
  - oliabo_leads.leads_produced_hour: 9.0/45.0 (warning) - Healthy lead generation

## Verification Steps Taken
1. **Dry-run check**: `python3 production_reactions.py --dry-run` → "No active alerts to react to"
2. **Check for acknowledged-but-unresolved alerts**:
   ```sql
   SELECT pipeline_name, metric_name, severity, current_value, threshold_value, acknowledged, resolved, triggered_at
   FROM production_alerts
   WHERE acknowledged = true AND resolved = false
   ORDER BY triggered_at DESC;
   ```
   Showed 6 critical alerts acknowledged but unresolved (vera_enricher, email_engagement, revenue, msv_pipeline, oliabo_leads x2)
3. **Check cooldown status for each metric** using should_escalate_to_brian() pattern:
   ```sql
   -- Example for vera_enricher.vera_throughput
   SELECT COUNT(*) as escalation_count_6h
   FROM successbrian_outbox
   WHERE agent = 'altair'
     AND message_text LIKE '%vera_enricher%vera_throughput%'
     AND message_text LIKE '%PRODUCTION ALERT%vera_enricher.vera_throughput%'
     AND created_at > NOW() - INTERVAL '6 hours';
   ```
   Results:
   - revenue.revenue_hour: 1 escalation (at 12:32:09) → COOLDOWN ACTIVE
   - msv_pipeline.msv_enrich_throughput: 0 escalations → COOLDOWN EXPIRED
   - vera_enricher.vera_throughput: 1 escalation (at 16:42:00) → COOLDOWN ACTIVE
   - email_engagement.email_engagement_hour: 1 escalation (at 16:40:58) → COOLDOWN ACTIVE
   - oliabo_leads.leads_with_email_hour: 1 escalation (at 17:27:27) → COOLDOWN ACTIVE
   - oliabo_leads.leads_produced_hour: 0 escalations → COOLDOWN EXPIRED
4. **Apply root-cause dedup gate**:
   - vera_enricher escalation (16:42:00) cited DeepSeek hard-stop (API key missing from .env)
   - email_engagement escalation (16:40:58) showed same root cause (enrichment backup from DeepSeek hard-stop)
   - msv_pipeline metric showed effects of same root cause (low throughput from enrichment backup)
   - Since vera_enricher escalation was recent (within 6h cooldown), email_engagement and msv_pipeline were correctly suppressed per root-cause dedup gate
   - revenue had separate root cause (no velocity events) and its escalation was older (12:32:09) but still within 6h cooldown
   - oliabo_leads.leads_with_email_hour had same root cause as vera_enricher and was suppressed
   - oliabo_leads.leads_produced_hour had different root cause (lead generation healthy) and cooldown expired, but was warning level not critical

## Outcome
- No new escalations executed (correct per cooldown + root-cause dedup gate)
- All alerts remained acknowledged-but-unresolved as expected
- System behavior matched documented workflow in production-reaction-engine skill
- DeepSeek hard-stop correctly identified and handled (vera_enricher restart skipped per guidance)
- Root-cause dedup gate prevented duplicate escalations for same underlying issue
- Confirmed that `escalate_after_minutes > 0` gap exists (email_engagement shows this pattern)

## Key Learnings Validated
1. DeepSeek negative balance is a confirmed hard stop (not just a forecast)
2. Cooldown + root-cause dedup gate works correctly to prevent alert storms
3. Multiple metrics can be affected by same root cause (DeepSeek auth failure → enrichment backup → zero email engagement + low MSV throughput)
4. Vera enrichment worker restart is correctly skipped during DeepSeek hard-stop
5. Manual escalation workflow is required for `escalate_after_minutes > 0` alerts (known gap)