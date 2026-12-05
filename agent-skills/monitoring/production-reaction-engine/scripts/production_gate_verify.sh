#!/bin/bash
# Production Reaction Gate Verification — consolidated 6-step gate.
# Run in cron context to determine [SILENT] vs actionable reaction.
#
# Encapsulates the verification gate from the production-reaction-engine skill:
#   1. Dry-run check (production_reactions.py --dry-run)
#   2. DB state: acknowledged=true AND resolved=false alerts
#   3. 6h cooldown check per (pipeline, metric) via should_escalate_to_brian() pattern
#   4. DeepSeek hard-stop status (DEPROVISIONED / negative / HTTP 401/402)
#   5. Stale-recovery check: latest production_hourly bucket alert_triggered status
#   6. Root-cause dedup across sibling metrics
#
# Usage: bash scripts/production_gate_verify.sh [DB_NAME]
#   DB_NAME defaults to ecosystem_central
#
# Output: decision matrix per metric + final ACT/SILENT recommendation

DB="${1:-ecosystem_central}"
NOW_FMT=$(date '+%Y-%m-%d %H:%M:%S %Z')

echo "=== Production Reaction Gate Verification ==="
echo "Timestamp: $NOW_FMT"
echo ""

# ─── Step 1: Dry-run ────────────────────────────────────────
DRY_RUN=$(python3 /home/successbrian/.hermes/scripts/production_reactions.py --dry-run 2>&1)
echo "--- Step 1: Dry-run ---"
echo "$DRY_RUN"
echo ""

# ─── Step 2: Distinct acknowledged-but-unresolved alerts ──
echo "--- Step 2: Active alert pairs (acknowledged=true, resolved=false) ---"
PAIRS=$(psql -d "$DB" -t -A --no-psqlrc -c "
    SELECT DISTINCT ON (pipeline_name, metric_name)
        pipeline_name, metric_name, severity, triggered_at
    FROM production_alerts
    WHERE acknowledged = true AND resolved = false
    ORDER BY pipeline_name, metric_name, triggered_at DESC;
")
echo "$PAIRS"
echo ""

# ─── Step 3-6: Per-metric gate evaluation ───────────────────
echo "--- Per-metric gate evaluation ---"
echo "FORMAT: metric | cooldown | deepseek | latest_bucket | root_cause_dedup | DECISION"
echo ""

DEEPSEEK_STATUS="UNKNOWN"
DS_CHECK=$(bash /home/successbrian/.hermes/scripts/check-deepseek-balance.sh 2>/dev/null)
if echo "$DS_CHECK" | grep -q "DEPROVISIONED\|KEY_NOT_FOUND"; then
    DEEPSEEK_STATUS="DEPROVISIONED"
elif echo "$DS_CHECK" | grep -q "NEGATIVE"; then
    DEEPSEEK_STATUS="NEGATIVE"
elif echo "$DS_CHECK" | grep -q "401\|402\|AUTH"; then
    DEEPSEEK_STATUS="AUTH_FAILURE"
else
    DEEPSEEK_STATUS="AVAILABLE"
fi
echo "DeepSeek status: $DEEPSEEK_STATUS"
echo ""

# Metric groups for root-cause dedup
DEEPSEEK_METRICS="vera_enricher.vera_throughput email_engagement.email_engagement_hour email_engagement.emails_sent_hour oliabo_leads.leads_with_email_hour msv_pipeline.msv_enrich_throughput"
REVENUE_METRICS="revenue.revenue_hour revenue.revenue_day revenue.deals_sold_24h revenue.flip_deals_24h"

FINAL="SILENT"

while IFS='|' read -r pipeline metric severity triggered; do
    [ -z "$pipeline" ] && continue

    COOLDOWN="EXPIRED"
    COUNT=$(psql -d "$DB" -t -A --no-psqlrc -c "
        SELECT COUNT(*) FROM successbrian_outbox
        WHERE message_text LIKE '%${pipeline}%${metric}%'
          AND message_text LIKE '%PRODUCTION ALERT%${pipeline}.${metric}%'
          AND created_at >= NOW() - INTERVAL '6 hours'
          AND message_text NOT LIKE '%DeepSeek%';
    " 2>/dev/null)
    [ "$COUNT" != "0" ] && COOLDOWN="IN_COOLDOWN($COUNT)"

    # Stale-recovery check
    LATEST=$(psql -d "$DB" -t -A --no-psqlrc -c "
        SELECT metric_value, target_value, alert_triggered, hour_bucket
        FROM production_hourly
        WHERE pipeline_name = '${pipeline}' AND metric_name = '${metric}'
        ORDER BY hour_bucket DESC LIMIT 1;
    " 2>/dev/null)
    ALERT_TRIGGERED="unknown"
    if echo "$LATEST" | grep -q '|t$'; then ALERT_TRIGGERED="true"; fi
    if echo "$LATEST" | grep -q '|f$'; then ALERT_TRIGGERED="false"; fi
    LATEST_VAL=$(echo "$LATEST" | cut -d'|' -f1)
    TARGET_VAL=$(echo "$LATEST" | cut -d'|' -f2)
    BUCKET=$(echo "$LATEST" | cut -d'|' -f4)

    # Root-cause dedup
    ROOT_CAUSE="N/A"
    for grp_name in "DeepSeek:$DEEPSEEK_METRICS" "Revenue:$REVENUE_METRICS"; do
        grp_label=$(echo "$grp_name" | cut -d: -f1)
        grp_metrics=$(echo "$grp_name" | cut -d: -f2)
        echo "$grp_metrics" | tr ' ' '\n' | grep -q "^${pipeline}\.${metric}$" || continue
        SIBLING_ESCALATED="false"
        for sm in $grp_metrics; do
            sp=$(echo "$sm" | cut -d. -f1)
            smn=$(echo "$sm" | cut -d. -f2)
            SC=$(psql -d "$DB" -t -A --no-psqlrc -c "
                SELECT COUNT(*) FROM successbrian_outbox
                WHERE message_text LIKE '%${sp}%${smn}%'
                  AND message_text LIKE '%PRODUCTION ALERT%${sp}.${smn}%'
                  AND created_at >= NOW() - INTERVAL '6 hours'
                  AND message_text NOT LIKE '%DeepSeek%';
            " 2>/dev/null)
            [ "$SC" != "0" ] && SIBLING_ESCALATED="true"
        done
        if [ "$SIBLING_ESCALATED" = "true" ]; then
            ROOT_CAUSE="${grp_label}(sibling_in_cooldown)"
            break
        fi
    done

    DECISION="ACT"
    REASON=""

    if echo "$DEEPSEEK_METRICS" | grep -q "^${pipeline}\.${metric}$"; then
        if [ "$DEEPSEEK_STATUS" != "AVAILABLE" ]; then
            if [ "$COOLDOWN" = "EXPIRED" ] && [ "$ROOT_CAUSE" = "N/A" ]; then
                DECISION="ESCALATE_MANUAL"
                REASON="DeepSeek $DEEPSEEK_STATUS — skip auto-fix, escalate with guidance"
            else
                DECISION="SILENT"
                REASON="DeepSeek $DEEPSEEK_STATUS — in cooldown or root-cause dedup"
            fi
        elif [ "$COOLDOWN" != "EXPIRED" ]; then
            DECISION="SILENT"
            REASON="Cooldown active"
        fi
    elif [ "$COOLDOWN" != "EXPIRED" ]; then
        DECISION="SILENT"
        REASON="Cooldown active"
    elif [ "$ALERT_TRIGGERED" = "false" ]; then
        DECISION="SILENT"
        REASON="Stale recovery (alert_triggered=false @ $BUCKET)"
    elif echo "$REVENUE_METRICS" | grep -q "^${pipeline}\.${metric}$"; then
        if [ "$ROOT_CAUSE" != "N/A" ]; then
            DECISION="SILENT"
            REASON="Root-cause dedup: $ROOT_CAUSE"
        fi
    fi

    [ "$DECISION" = "ACT" ] && FINAL="ACT"

    echo "${pipeline}.${metric} | ${COOLDOWN} | DS=${DEEPSEEK_STATUS} | ${LATEST_VAL}/${TARGET_VAL} trig=${ALERT_TRIGGERED}@${BUCKET} | ${ROOT_CAUSE} | ${DECISION}: ${REASON}"
done < <(echo "$PAIRS")

echo ""
echo "=== FINAL: $FINAL ==="
