# Sep 17 2026 — Production Reactions Run

**Context**: Cron job, no user present. Ran `production_reactions.py --dry-run` followed by live execution (not dry-run).

## Dry-run result
6 alerts surfaced — all below target and would-be reacted to.

## Fixes executed (LIVE run)
- `oliabo_leads.leads_produced_hour` (12/45, warning) → diagnostic only; 12 entries in last hour (below 45 target)
- `oliabo_leads.leads_with_email_hour` (12/40, warning) → 0 enriched records; will escalate after 60 min
- `email_engagement.emails_sent_hour` (35/100, warning) → 0 enriched records; will escalate after 30 min
- `revenue.revenue_hour` (0/6.85, critical) → diagnostic; 0 velocity events (7d); **cooldown active → escalation suppressed**
- `vera_enricher.vera_throughput` (0/100, critical) → **HUP sent to PID 52352** — but DeepSeek DEPROVISIONED (`{"error":"KEY_NOT_FOUND"}`); throughput remained 0.0 (HUP ineffective)
- `email_engagement.email_engagement_hour` (0/5, critical) → 0 enriched records; will escalate after 30 min

## Correction
Original version of this reference claimed "DeepSeek was NOT in hard-stop state" and that the HUP "recovered the worker." **This was incorrect.** DeepSeek was DEPROVISIONED (`{"error":"KEY_NOT_FOUND"}`, no key in altair `.env`). The script does not check DeepSeek status before executing fixes, so it executed the HUP despite the hard-stop. The HUP was ineffective — vera throughput remained 0.0. See `references/2026-09-17-vera-hup-despite-deepseek-deprovisioned.md` for the confirmed gap and full analysis.

## Diagnostics confirmed
- `check_revenue_pipeline()` → 0 velocity_events (7d), $0 revenue. `velocity_events` table has 25 rows total, last data July 11 (74 days dead). Deal pipeline: 5561 SCRAPPED, 3490 GRADED, 32 DISCOVERED, 0 SOLD/SETTLED. Flip pipeline: 426 deals, $52,212 potential. **Root cause confirmed: velocity_events DEAD for 74+ days.**
- `check_email_pipeline()` → 0 enriched records across 5 oliabo pipelines (edina, fresno, atlanta, chicago, nashville). Pipeline fully blocked.
- `check_oliabo_scrapers()` → 12 pipeline entries in last hour (below 45 target, scrapers active).

## Unresolved issues
- `production_hourly` still stale — last bucket 01:00 CDT Sep 17 showed vera 0.0/100 (alert_triggered=true), revenue 0.0/6.85 (alert_triggered=true).
- Revenue $0/hr/day — velocity_events dead since July 11. No repair path via auto-fix.
- Email enrichment fully blocked (0 records across 5 pipelines). DeepSeek hard-stop blocks all enrichment.
- DeepSeek DEPROVISIONED — manual account provisioning at platform.deepseek.com/account required.

## Escalation status
- Revenue last escalated Sep 16 22:00 CDT (>6h, cooldown active → suppressed this run)
- Vera HUP executed but ineffective (DeepSeek hard-stop)
- 3 auto-escalation timers set for diagnostic-only metrics (will fire if not resolved)
- No manual escalation triggered this run