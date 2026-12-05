# Verify-Then-Execute Pattern (Active Alerts)

Use this pattern when `production_reactions.py --dry-run` returns alerts (NOT the empty case — see `references/dry-run-empty-latest-bucket-gate.md`).

## Workflow

1. **Dry-run first**: `python3 production_reactions.py --dry-run`
2. **Independent DB verification** — query each metric's source tables directly, do NOT trust the script's internal diagnostics alone. Key checks:

   | Alert | Verification query |
   |-------|-------------------|
   | oliabo_leads.leads_produced_hour | `SELECT count(*) FROM people.pipelines WHERE pipeline LIKE 'oliabo_%' AND created_at > NOW() - INTERVAL '1 hour'` (people schema — needs PGPASSWORD or postgres user) |
   | oliabo_leads.leads_with_email_hour | `SELECT count(*) FROM people.pipelines WHERE pipeline IN ('oliabo_edina','oliabo_fresno','oliabo_atlanta','oliabo_chicago','oliabo_nashville') AND status IN ('prospect','enriched','hot','contacted')` |
   | revenue.revenue_hour | `SELECT status, count(*) FROM deal_pipeline GROUP BY status; SELECT count(*), sum(profit) FROM flip_pipeline_deals; SELECT count(*), sum(revenue_usd) FROM velocity_events WHERE timestamp > NOW() - INTERVAL '7 days'; SELECT count(*) FROM deal_pipeline WHERE status IN ('SOLD','SETTLED')` |
   | vera_enricher.vera_throughput | `pgrep -f vera_enrich` + `ps aux` to confirm process state |
   | email_engagement.* | Same as leads_with_email (shared root cause: 0 enriched) |

3. **Check cooldowns** before executing: query `successbrian_outbox` for recent escalations matching the pipeline+metric to avoid duplicate alerts (6h cooldown per `should_escalate_to_brian`).

4. **Execute fixes** — run `production_reactions.py` (without --dry-run). The script handles:
   - Running each alert's fix function from its reaction map
   - Marking alerts acknowledged
   - Cooldown-gated escalation suppression
   - `escalate_after_minutes` scheduling for deferred escalation

## Key Findings (Sep 19 cron)

- **Email pipeline 0-enriched triggers 3 alerts** (`leads_with_email_hour`, `email_engagement_hour`, `emails_sent_hour`) — they share one root cause. Executing fixes acknowledges all three; escalation fires in 30-60 min if still unresolved.
- **Revenue** enters cooldown after first escalation. Even if still critical, the next run suppresses escalation until the 6h window clears. Requires Brian decision.
- **Vera enricher**: `pgrep -f vera_enrich` may find fewer processes than expected — HUP can cause consolidation. Verify post-HUP with `pgrep -af vera_enrich`.
- **production_alerts table**: uses `triggered_at` (NOT `created_at`) for timestamp column. Querying `created_at` will error.
- **People schema**: `people.pipelines` requires PGPASSWORD auth or postgres user — peer auth from CLI fails. Use `PGPASSWORD=sombalance psql -h 127.0.0.1 -U postgres -d people_unified` or equivalent.
