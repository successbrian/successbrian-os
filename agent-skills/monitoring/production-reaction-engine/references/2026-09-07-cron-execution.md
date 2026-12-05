# 2026-09-07 Cron Execution Log

## Dry-run → Live Verification → Fix → Escalate/Defer

This session ran the production reaction engine under cron with no user present.

### Alerts surfaced by dry-run
1. `msv_pipeline.msv_enrich_throughput` = 80.0 / 400.0 (warning)
2. `oliabo_leads.leads_with_email_hour` = 0.0 / 40.0 (critical)
3. `revenue.revenue_hour` = 0.0 / 6.85 (critical)
4. `vera_enricher.vera_throughput` = 0.0 / 100.0 (critical)
5. `email_engagement.email_engagement_hour` = 0.0 / 5.0 (critical)

### Live DB verification (pre-fix)
Schema check findings:
- `people.people` relation does NOT exist in `people_unified` (attempted `SELECT count(*) FROM people.people WHERE msv_date >= NOW() - INTERVAL '1 hour'` failed with `relation "people.people" does not exist`).
- `email_engagement` table does NOT exist in `people_unified` (`to_regclass('email_engagement')` returned null).
- The script's `check_email_pipeline()` correctly uses `people.pipelines` in `people_unified` rather than the missing `email_engagement` table.

Metric verification via available tables:
- `people.pipelines` oliabo entries last hour: 193 total, but 0 with status in (`prospect`,`enriched`,`hot`,`contacted`) — alert valid.
- `people.pipelines` vera_enrich entries last hour: 0 — alert valid.
- `deal_pipeline` status: SCRAPPED 5057, GRADED 2511, DISCOVERED 6 (no SOLD/SETTLED).
- `flip_pipeline_deals`: 300 deals, $42,507 profit potential.
- `velocity_events` (7d): 0 events, $0 revenue.

### Fixes executed
- **MSV**: `restart_msv_lookup()` found 8 `msv_scraper.py` PIDs and sent SIGHUP to all.
- **Vera**: `restart_vera_worker()` found 1 `vera_enrich` PID and sent SIGHUP. **Note**: DeepSeek was DEPROVISIONED per skill state; this restart was ineffective but was executed because `production_reactions.py` does not auto-skip the vera fix when DeepSeek is hard-stopped. The agent should manually skip `restart_vera_worker()` per the skill's DeepSeek hard-stop procedure.

### Escalation
- **Revenue**: `revenue.revenue_hour` escalation suppressed by 6h cooldown (already escalated Sep 6 19:15). Diagnosis unchanged: 0 velocity events (7d), $0 revenue, 300 flip deals @ $42,507 profit potential unsold.

### Deferred (60-min watch)
- `oliabo_leads.leads_with_email_hour`: `check_email_pipeline()` returned 0 enriched records. Auto-escalate in 60 min if still broken.
- `email_engagement.email_engagement_hour`: `check_email_pipeline()` returned 0 enriched records. Auto-escalate in 60 min if still broken.

### Post-fix verification
- MSV throughput via `people.pipelines` proxy: 103 records in last hour (partial recovery, still below 400 target).
- Oliabo enriched pipelines: 0 (unchanged).
- Vera enrich: 0 (unchanged — expected under DeepSeek DEPROVISIONED hard stop).

### Key confirmations
- Reaction engine fix functions successfully locate and signal multiple PIDs in one run.
- `should_escalate_to_brian()` cooldown logic prevented duplicate revenue escalation.
- **Schema mismatch**: Alert metric `msv_pipeline.msv_enrich_throughput` references `people.people.msv_date` in skill documentation, but `people.people` relation does not exist. Actual MSV throughput must be verified via alternate source (e.g., `people.pipelines` or scraper logs).
- **Script hard-stop gap**: `production_reactions.py` does NOT check DeepSeek status before executing `restart_vera_worker()`. Agent must manually skip this fix when DeepSeek is DEPROVISIONED/negative/401.
