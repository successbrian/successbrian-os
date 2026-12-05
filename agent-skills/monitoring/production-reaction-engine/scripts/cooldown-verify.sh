#!/bin/bash
# Per-metric cooldown verification — run via terminal in cron context.
# Use when execute_code is blocked (cron mode) or when the SQL-based
# cooldown-check.sql needs per-metric precision.
#
# Excludes DeepSeek DEPROVISIONED HARD STOP broadcasts from cooldown
# checks (see references/cooldown-false-positive-pitfall.md).
#
# Usage: bash scripts/cooldown-verify.sh [DB_NAME]
#   DB_NAME defaults to ecosystem_central
#
# Output: one line per metric — IN_COOLDOWN or EXPIRED

DB="${1:-ecosystem_central}"
METRICS=(
  "oliabo_leads.leads_produced_hour"
  "oliabo_leads.leads_with_email_hour"
  "revenue.revenue_hour"
  "revenue.revenue_day"
  "revenue.deals_sold_24h"
  "vera_enricher.vera_throughput"
  "email_engagement.email_engagement_hour"
  "email_engagement.emails_sent_hour"
  "msv_pipeline.msv_enrich_throughput"
)

echo "=== Per-metric cooldown (excl DeepSeek broadcast, 6h window) ==="
for metric in "${METRICS[@]}"; do
    pipeline=$(echo "$metric" | cut -d. -f1)
    metric_name=$(echo "$metric" | cut -d. -f2)
    result=$(psql -d "$DB" -t -A --no-psqlrc -c "
        SELECT COUNT(*) FROM successbrian_outbox
        WHERE message_text LIKE '%${pipeline}%${metric_name}%'
          AND message_text LIKE '%PRODUCTION ALERT%${pipeline}.${metric_name}%'
          AND created_at >= NOW() - INTERVAL '6 hours'
          AND message_text NOT LIKE '%DeepSeek%';
    ")
    if [ "$result" = "0" ]; then
        echo "$metric: EXPIRED"
    else
        echo "$metric: IN_COOLDOWN ($result matches)"
    fi
done
