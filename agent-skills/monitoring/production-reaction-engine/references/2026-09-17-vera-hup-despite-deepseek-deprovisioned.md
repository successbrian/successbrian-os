# Sep 17 2026 — Vera HUP Executed Despite DeepSeek DEPROVISIONED

## What Happened
`production_reactions.py` (live run) executed `restart_vera_worker()` → sent SIGHUP to PID 52352 for `vera_enricher.vera_throughput` alert.

**But**: DeepSeek was DEPROVISIONED (`{"error":"KEY_NOT_FOUND"}`, no `DEEPSEEK_API_KEY` in altair `.env`; `.env.bak` contained a key — likely removed).

Per skill's DeepSeek hard-stop procedure, `restart_vera_worker()` should have been SKIPPED. The script does not check DeepSeek status before executing fixes.

## Outcome
- Vera throughput remained 0.0 in latest `production_hourly` bucket (01:00 CDT Sep 17)
- HUP was ineffective — process blocked by upstream auth failure, not stale PID
- Revenue escalation suppressed (6h cooldown active)
- 3 auto-escalation timers set for diagnostic-only metrics (all 0 enriched records):
  - `oliabo_leads.leads_with_email_hour` (60min)
  - `email_engagement.emails_sent_hour` (30min)
  - `email_engagement.email_engagement_hour` (30min)
- `oliabo_leads.leads_produced_hour` diagnostic only (12 entries/hr vs 45 target)

## Root Cause
DeepSeek DEPROVISIONED blocks ALL DeepSeek-dependent enrichment:
- `vera_enricher.vera_throughput`
- `email_engagement.*`
- `oliabo_leads.leads_with_email_hour`
- `msv_pipeline.msv_enrich_throughput`

Revenue zero 74+ days (since Jul 11), 0 velocity events, $0 revenue regardless of deal pipeline state.

## Script Gap Confirmed
`production_reactions.py` still lacks pre-fix DeepSeek status check. The skill documents this pitfall but the script has not been patched to enforce it.

## Action Required
Brian to decide on DeepSeek account provisioning at `platform.deepseek.com/account`. Without it, all enrichment/email/revenue fixes remain blocked.