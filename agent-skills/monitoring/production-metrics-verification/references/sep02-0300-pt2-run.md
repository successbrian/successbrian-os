# Sep 2 2026 — 03:00 CT Production Reaction Run (Part 2)

## Pre-Run Script Output vs DB Reality

The pre-run script reported 3 alerts:
- `oliabo_signups.personal_signups_monthly = 0` (target 30)
- `oliabo_signups.personal_signups_daily = 0` (target 1)
- `email_engagement.email_engagement_hour = 0` (target 5)

### What DB verification revealed

**Oliabo signups**: 10 `closed_won` rows exist in `oliabo_pipelines` (all from Aug 10 batch). Zero new signups since Aug 10 = real conversion funnel stall, not a metric bug. `oliabo_leads` producing 106/hr fresh — leads are abundant, signups are zero.

**MSV throughput**: 472–653/hr vs 2708 target. Root cause: SOCKS5 proxy `100.118.196.66:1080` is DOWN. curl returns `000PROXY FAIL`. 47 worker processes alive but all stuck in `ERR_PROXY_CONNECTION_FAILED` loops.

**Vera enricher**: Worker alive (PID 29624) but 0 throughput. Queue empty (0 pending `vera_enrich` tasks). Worker exited gracefully after queue exhaustion.

**Revenue/Email**: $0 revenue, 0 deals, 0 emails sent/hr. No active outreach.

**Metrics bug**: `oliabo_leads.leads_produced_hour` = 0 (alerts 1022, 1035, 1037) — FALSE ALERT. Real data: 106 leads/hr, 3,278/24h. Metric computation query is stale.

## Key DB Discoveries

### leads_db is an empty shell
- Contains only `test_emails`, `test_people`
- Zero real lead, signup, or pipeline tables
- Pre-run script queried `leads_db.lead_scraper.oliabo_leads` → `relation does not exist`

### lead_scraper is a schema, not a database
- Lives in `ecosystem_central` as `lead_scraper` schema
- Real tables: `oliabo_leads` (1,049,541 rows), `oliabo_edina_leads`
- Active feed writes here

### production_alerts is the authoritative source
- 40+ unresolved alerts in `ecosystem_central.production_alerts`
- Pre-run script reported 3; actual count was 30+
- Script output is NOT ground truth for alert state

## Escalation

Wrote consolidated priority-1 escalation to `successbrian_outbox` (ID 49314) covering:
1. Oliabo conversion funnel stall (0 signups since Aug 10 despite 106 leads/hr)
2. MSV proxy failure (SOCKS5 down, 47 workers stuck)
3. Vera queue empty (no pending tasks)
4. Revenue $0 / email silent
5. Metrics bug (false alerts from stale queries)

## Meghan Alpha Observation

Running cycles with empty intel buffer and no AnythingLLM memory context. Noted for monitoring — if persists 3+ cycles, flag as degraded state.

## Anti-Patterns Confirmed This Run

- **Pre-run ≠ ground truth**: Script reported 3 alerts; DB showed 30+
- **Empty database confusion**: `leads_db` is a shell; real data in `ecosystem_central`
- **Proxy failure ≠ worker failure**: MSV workers alive but 100% blocked by dead proxy
- **Zero signups ≠ metric bug**: 10 closed_won exist; gap is real conversion stall
- **Metrics can be completely stale**: `oliabo_leads.leads_produced_hour = 0` while real table shows 106/hr
