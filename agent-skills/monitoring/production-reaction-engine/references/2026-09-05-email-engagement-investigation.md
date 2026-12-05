# Email Engagement Alert Investigation - 2026-09-05

## Alert Details
- Pipeline: email_engagement
- Metric: email_engagement_hour
- Current: 0.0
- Target: 5.0
- Severity: critical
- Description: Email engagement (opens+clicks) at zero - verify emails sending and content

## Investigation Steps Performed

1. **Checked active alerts** via `production_reactions.py --alerts`:
   - Found 5 active alerts for this metric (IDs 1402 unacknowledged, others acknowledged)
   - The unacknowledged alert triggered at 07:06:56 CDT

2. **Verified live DB state** for email engagement:
   - Queried `vw_lead_email_tracking` for emails sent in last hour: 0
   - Queried `vw_email_campaign_performance` for recent campaigns: 0 sent
   - Confirmed no email sending activity in the last hour

3. **Checked enrichment pipeline** via `check_email_pipeline()` function:
   - Query: count of people.pipelines with status in ('prospect','enriched','hot','contacted') for oliabo_* pipelines
   - Result: 0 enriched pipeline records
   - Function returned False, indicating pipeline is empty

4. **Examined related tables**:
   - `email_recipients`, `email_links`, `email_campaigns` tables exist but show no recent activity
   - No email campaigns with sent_at in last hour

## Root Cause
The email engagement metric (opens+clicks) is zero because:
- No emails are being sent in the last hour (email sender pipeline stalled)
- Consequently, there are no opportunities for opens or clicks
- The enrichment pipeline for oliabo leads is also empty, indicating no new leads to email

## Recommended Actions
1. **Investigate email sender pipeline**:
   - Check if email_sender process (or equivalent) is running
   - Verify A2A message flow to email sender
   - Check velocity_events for email_sender stream in last hour

2. **Investigate oliabo lead generation and enrichment**:
   - Verify oliabo scrapers are producing leads
   - Check that leads are being enriched and entering pipeline with status 'prospect'

3. **If pipelines are stalled**, consider restarting relevant workers:
   - Email sender workers (if any)
   - Oliabo scraper/enrichment workers

## References
- Production reaction engine: `skill_view(name='production-reaction-engine')`
- Alert querying: `production_reactions.py --alerts`
- Email pipeline check: `check_email_pipeline()` function in production_reactions.py
- Table structures: `vw_lead_email_tracking`, `vw_email_campaign_performance`

## Status
Investigation completed at approximately 09:20 CDT. No immediate fix applied; alert will escalate to Brian after 60 minutes if not resolved.