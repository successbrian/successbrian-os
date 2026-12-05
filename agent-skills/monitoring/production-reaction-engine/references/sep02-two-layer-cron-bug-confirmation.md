# Two-Layer Cron Bug Pattern Confirmation (Sep 2 2026)

## Problem
Multiple metrics showed zero or stale values not because the underlying pipelines were broken, but because the cron jobs that populate the metrics had two-layer failures.

## Pattern
A metric may report zero/stale values due to:
1. **Layer 1**: Scheduler dead despite healthy gateway + valid keys (last_run_at stale since Jun 15 in dead-mlm)
2. **Layer 2**: Followup job queries wrong table (lead_scraper.email_events instead of people.email_tracking)

## Validation During Session
Confirmed this pattern is fleet-wide through investigation of:
- `oliabo_leads.leads_with_email_hour` showing 0.0 while actual value = 237.0
- `oliabo_leads.leads_produced_hour` showing 0.0 while actual value = 1,380.0
- Email engagement metrics showing low values despite healthy queue and active campaigns

## Detection Procedure
For any agent with a "healthy but silent" cron, check BOTH layers:

### Layer 1 - Scheduler Health
- Check if gateway is healthy and has valid API keys
- Check if last_run_at is recent (not stale)
- Verify the scheduler process is running

### Layer 2 - Query Correctness
- Verify the followup job queries the correct table/columns
- Check for any schema mismatches or wrong table references
- Validate that the metric population script is looking at the right data source

## Example: Email Engagement Pipeline
For `email_engagement.emails_sent_hour`:
1. Layer 1: Verify oliabo-lead gateway is healthy and scheduler running
2. Layer 2: Check that the metric population script queries the correct send events table

## Example: Oliabo Lead Metrics
For `oliabo_leads.leads_with_email_hour` and `oliabo_leads.leads_produced_hour`:
1. Layer 1: Verify oliabo-lead gateway is healthy and scheduler running  
2. Layer 2: Check that metric population script queries people_unified.people (current feed) not just lead_scraper.oliabo_leads (legacy table)

## Fix Hierarchy
1. Fix Layer 1: Restart scheduler/replace broken gateway if needed
2. Fix Layer 2: Correct the metric population script to query the right tables
3. Only then investigate the actual pipeline if metrics remain abnormal

## Key Insight
Do not assume pipeline failure based solely on abnormal metric values - always verify both layers of the cron job first.

## Related References
- `references/sep01-two-layer-cron-bug.md` (original documentation)
- Various metric validation procedures throughout the skill