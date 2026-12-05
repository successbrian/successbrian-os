# SQL Verification Patterns (cron-safe, no Python import needed)

When running from a cron context where the Python toolchain may be unavailable,
verify cooldown state and acknowledge status directly via psql.

## Column-name pitfalls

- `production_hourly` uses `hour_bucket` and `recorded_at` — NOT `created_at`.
  A psql query with `ORDER BY created_at` fails with "column does not exist".
- `successbrian_outbox` uses `created_at` (not `sent_at`), `agent`
  (not `recipient`), `message_text` (not `subject`). The `message_text`
  column contains concatenated multi-line messages.

## Cooldown status check (mimics should_escalate_to_brian())

```sql
SELECT pipeline_name, metric_name,
  CASE WHEN EXISTS (
    SELECT 1 FROM successbrian_outbox
    WHERE agent = 'altair'
      AND message_text LIKE '%' || a.pipeline_name || '%' || a.metric_name || '%'
      AND message_text LIKE '%PRODUCTION ALERT%'
      AND message_text LIKE '%' || a.pipeline_name || '.' || a.metric_name || '%'
      AND created_at > NOW() - INTERVAL '6 hours'
  ) THEN 'IN COOLDOWN (do NOT re-escalate)'
    ELSE 'COOLDOWN EXPIRED'
  END as cooldown_status
FROM production_alerts a
WHERE resolved = false AND acknowledged = true
  AND a.pipeline_name IN ('revenue','vera_enricher','email_engagement','oliabo_leads','msv_pipeline')
  AND a.metric_name IN ('revenue_hour','vera_throughput','email_engagement_hour',
                        'emails_sent_hour','leads_with_email_hour','leads_produced_hour',
                        'msv_enrich_throughput','msv_enrich_completed_today')
ORDER BY cooldown_status, a.triggered_at DESC;
```

## Root-cause dedup gate

After determining which metrics have expired cooldowns, check whether each
shares a root cause with an IN-COOLDOWN sibling metric. If so, do NOT
escalate — the root cause is already being tracked.

**DeepSeek hard-stop root cause** (Sep 6 2026): balance -$0.35, API key
missing from .env. This single root cause manifests as zero throughput
across vera_enricher, email_engagement, msv_pipeline, and
oliabo_leads.leads_with_email_hour. When ANY of these is IN COOLDOWN,
all siblings sharing this root cause are suppressed even if their
individual cooldown has expired.

## DeepSeek hard-stop verification

Check the balance and key presence before any enrichment-related fix:
```bash
# Balance check (returns JSON with balance/status/action_required)
bash scripts/check-deepseek-balance.sh

# Key presence in .env (0 = key missing = hard-stop)
grep -c "deepseek" ~/.hermes/profiles/altair/.env
```

## DB transient recovery mode handling

When psql queries fail with `FATAL: the database system is in recovery mode`,
this may be transient (PostgreSQL crash recovery after a restart or checkpoint).
Do NOT treat it as a permanent outage — retry after a brief delay and verify
with `pg_isready` and `pg_is_in_recovery()`:

```bash
# Check readiness and recovery status
pg_isready -h 127.0.0.1        # expect "accepting connections"
PGPASSWORD=your-password-here psql -h 127.0.0.1 -U postgres -d postgres \
  -c "SELECT pg_is_in_recovery();"   # expect "f" (false = not in recovery)

# If still in recovery, wait ~10s and retry
sleep 10
PGPASSWORD=your-password-here psql -h 127.0.0.1 -U postgres -d ecosystem_central \
  -c "SELECT 1;"
```

**Pattern**: A psql error `FATAL: the database system is in recovery mode`
followed by successful reconnection within seconds indicates a transient
crash-recovery window. Retry the full SQL verification queries after confirming
the DB is back online. Observed during Sep 6 2026 cooldown verification — the
DB briefly entered recovery mid-query, then self-recovered; no data loss.

## MSV HUP etime guard

Before re-applying HUP to msv_scraper.py processes, check process elapsed
times. If ANY process has etime < 60 min, the fix was recently applied —
do NOT re-apply (destructive restart churn with throughput regression):
```bash
ps -eo pid,etime,args | grep "msv_scraper" | grep -v grep
```
