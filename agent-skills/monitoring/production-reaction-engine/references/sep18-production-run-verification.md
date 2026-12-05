# Production Reactions — Sep 18 11:08 CDT Verification Trail

## Context

Cron job ran `production_reactions.py --dry-run` → 6 active alerts found.
Followed with live execution (not dry-run) after DB verification confirmed all 6 problems persist.

## Pre-Execution Verification

All 6 metrics verified below target with `alert_triggered=true` at latest `production_hourly` bucket (2 minutes old):

| Pipeline.Metric | Current | Target | alert_triggered | Fix Function |
|---|---|---|---|---|
| oliabo_leads.leads_produced_hour | 12 | 45 | true | check_oliabo_scrapers |
| oliabo_leads.leads_with_email_hour | 12 | 40 | true | check_email_pipeline |
| revenue.revenue_hour | 0 | 6.85 | true | check_revenue_pipeline |
| vera_enricher.vera_throughput | 57 | 100 | true | restart_vera_worker |
| email_engagement.email_engagement_hour | 0 | 5 | true | check_email_pipeline |
| email_engagement.emails_sent_hour | 0 | 100 | true | check_email_pipeline |

**When dry-run finds alerts**: execute fixes directly. The verification gates (`dry-run-empty-latest-bucket-gate.md`, `sep10-empty-dry-run-live-state-gate.md`) apply ONLY when dry-run returns "No active alerts to react to."

## Post-Execution Results

All 6 alerts acknowledged at 11:08:58 CDT. No duplicate escalations fired.

### Diagnostic Findings (from fix functions)

**Revenue — CRITICAL**: 0 velocity_events in 7 days despite 5,562 scraped / 3,490 graded deals in deal_pipeline, 426 flip_pipeline_deals ($52K potential). Revenue pipeline dead at $0 MRR. Bottleneck: no velocity events flowing, not deal sourcing. Escalation suppressed (outbox entry from 07:20 CDT, within 6h cooldown).

**Email/Oliabo enrichment — BLOCKED**: 0 enriched pipeline records across all 5 geographic Oliabo pipelines. Root cause: DeepSeek API key HTTP 401 hard-stop halts entire chain (MSV → Holehe → Social → Vera → Email). Escalation deferred per escalate_after_minutes timing (30-60 min).

**Vera**: HUP sent to PID 18555. Throughput 57/100 — still below target after restart.

**Oliabo leads**: 12 pipeline entries in last hour — actively producing, below 45/hr target.

## DB Connection for Verification Queries

- Database: `ecosystem_central` (NOT `altair`, NOT `leads_db`)
- Connection: `PGPASSWORD=sombalance psql -h 127.0.0.1 -U postgres -d ecosystem_central`
- Script connection: `/home/successbrian/.hermes/scripts/production_reactions.py` (uses psycopg2, env vars `ECOSYSTEM_HOST`/`ECOSYSTEM_USER`/`ECOSYSTEM_PASS`, defaults: 127.0.0.1/postgres/sombalance)

## Outbox Cooldown Check Pattern

```sql
SELECT message_text, created_at FROM successbrian_outbox
WHERE agent = 'altair'
  AND message_text LIKE '%PRODUCTION ALERT%'
  AND message_text LIKE '%{pipeline}%{metric}%'
  AND created_at > NOW() - INTERVAL '6 hours'
ORDER BY created_at DESC;
```

If rows returned → cooldown active, suppress escalation. The script's `should_escalate_to_brian()` handles this automatically.

## Key Patterns

- Fix functions are **diagnostic** (queries + HUP signals), not repairs. They produce state data and trigger worker restarts where applicable.
- `escalate_after_minutes=0` (revenue) → immediate escalation attempt (suppressed by cooldown if active)
- `escalate_after_minutes>0` (oliabo, email, vera) → deferred escalation if fix_worked=False
- Cooldown: 6 hours per (pipeline, metric) per outbox message matching pattern
