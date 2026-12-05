# Partial Processing State — Pitfall

When `production_reactions.py --dry-run` shows 1 alert and the actual run processes it (fix executed, alert acknowledged, escalation suppressed by cooldown), **0 unacknowledged alerts remain** — but other confirmed problems may have NO active alert to drive them.

This is NOT the "complete freeze" (which has 0 unacknowledged alerts from the start). This is a **partial processing state**: the engine ran, did its job, and left nothing in the queue — while 4+ confirmed problems (email pipeline blocked, oliabo underproducing) are invisible to the engine because their alerts are already acknowledged.

**Detection:** After running the engine, check: `SELECT * FROM production_alerts WHERE resolved=false AND acknowledged=true AND triggered_at > NOW() - INTERVAL '1 hour'` — if alerts exist here, they were processed but their underlying problems persist.

**Action:** For each confirmed problem without a fresh unacknowledged alert, run the manual fix sequence per the "Manual fix execution pattern" pitfall: query production_hourly, map to defined auto-fixes, execute them individually.

**Confirmed Sep 17 18:02 CDT:** 1 alert processed (revenue.revenue_hour), 0 escalations (cooldown), 0 unacknowledged remaining. But oliabo_leads.leads_with_email_hour (0 enriched in 24h), email_engagement.emails_sent_hour (0 enriched), email_engagement.email_engagement_hour (0 enriched), oliabo_leads.leads_produced_hour (11/45) all had confirmed problems without active alerts. Root cause: Vera at seed-limit 50/batch 5 → 0 enriched → cascade through email to revenue.
