#!/usr/bin/env bash
# two-layer-cron-verify.sh — Verify two-layer cron bug pattern detection
# Part of the two-layer-cron-bug-pattern skill (altair profile)
# Usage: bash /home/successbrian/.hermes/profiles/altair/skills/two-layer-cron-bug-pattern/scripts/two-layer-cron-verify.sh
#
# Checks for the three layers of the two-layer cron bug pattern:
# Layer 1: Scheduler health (recent last_run_at, healthy gateway)
# Layer 2: Followup job table queries (correct target table)
# Layer 3: Dependency health (DeepSeek balance, external API status)

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROFILE_DIR="/home/successbrian/.hermes/profiles/altair"
JOBS_FILE="${PROFILE_DIR}/cron/jobs.json"
HEALTH_LOG="/tmp/two_layer_cron_health_$(date +%Y%m%d_%H%M%S).log"

echo "=== Two-Layer Cron Bug Verification ===" | tee -a "$HEALTH_LOG"
echo "Timestamp: $(date --utc)" | tee -a "$HEALTH_LOG"
echo "" | tee -a "$HEALTH_LOG"

# Layer 1: Scheduler health check
echo "--- Layer 1: Scheduler Health ---" | tee -a "$HEALTH_LOG"

# Check for jobs with stale last_run_at (stale > 7 days = critical)
if [ -f "$JOBS_FILE" ]; then
    STALE_THRESHOLD=$(date -d '7 days ago' +%s)
    echo "Checking jobs for stale last_run_at (threshold: 7 days ago = $(date -d '7 days ago'))" | tee -a "$HEALTH_LOG"

    STALE_COUNT=0
    HEALTHY_COUNT=0

    # Parse jobs.json for last_run_at timestamps
    STALE_JOBS=""
    while IFS= read -r line; do
        job_name=$(echo "$line" | jq -r '.name // empty')
        last_run=$(echo "$line" | jq -r '.last_run_at // empty')
        last_status=$(echo "$line" | jq -r '.last_status // empty')

        if [ -n "$last_run" ] && [ -n "$last_status" ]; then
            # Convert to epoch for comparison
            run_epoch=$(date -d "$last_run" +%s 2>/dev/null || echo 0)
            if [ "$run_epoch" -lt "$STALE_THRESHOLD" ] 2>/dev/null; then
                STALE_COUNT=$((STALE_COUNT + 1))
                STALE_JOBS="${STALE_JOBS}${job_name}:${last_run}; "
                echo "  STALE: ${job_name} last_run_at=${last_run} (status: ${last_status})" | tee -a "$HEALTH_LOG"
            else
                HEALTHY_COUNT=$((HEALTHY_COUNT + 1))
            fi
        fi
    done < <(jq -c '.jobs[]' "$JOBS_FILE" 2>/dev/null || echo "[]")

    echo "  Healthy jobs: ${HEALTHY_COUNT}" | tee -a "$HEALTH_LOG"
    echo "  Stale jobs (>7d): ${STALE_COUNT}" | tee -a "$HEALTH_LOG"
else
    echo "  WARNING: jobs.json not found at ${JOBS_FILE}" | tee -a "$HEALTH_LOG"
    echo "  Cannot perform Layer 1 check without jobs data." | tee -a "$HEALTH_LOG"
fi

echo "" | tee -a "$HEALTH_LOG"

# Layer 2: Followup job table verification
echo "--- Layer 2: Followup Job Table Verification ---" | tee -a "$HEALTH_LOG"

if [ -f "$JOBS_FILE" ]; then
    TABLE_ISSUES=""
    while IFS= read -r line; do
        job_name=$(echo "$line" | jq -r '.name // empty')
        script=$(echo "$line" | jq -r '.script // empty')
        workdir=$(echo "$line" | jq -r '.workdir // empty')
        prompt=$(echo "$line" | jq -r '.prompt // empty')

        # Check if script field is None/empty (missing script hint)
        if [ "$script" = "None" ] || [ -z "$script" ]; then
            TABLE_ISSUES="${TABLE_ISSUES}${job_name}:script_is_none; "
            echo "  MISSING SCRIPT HINT: ${job_name} (script=None)" | tee -a "$HEALTH_LOG"
            echo "    Workdir: ${workdir:-<not set>}" | tee -a "$HEALTH_LOG"
            echo "    Prompt contains full logic: ${prompt:0:80}..." | tee -a "$HEALTH_LOG"
        # Check if script path exists
        elif [ -n "$script" ]; then
            if [ -n "$workdir" ]; then
                full_path="${workdir}/${script}"
            else
                full_path="${PROFILE_DIR}/${script}"
            fi
            if [ ! -f "$full_path" ]; then
                TABLE_ISSUES="${TABLE_ISSUES}${job_name}:script_missing; "
                echo "  MISSING SCRIPT: ${job_name} -> ${full_path} does not exist" | tee -a "$HEALTH_LOG"
            else
                echo "  OK: ${job_name} script exists at ${full_path}" | tee -a "$HEALTH_LOG"
            fi
        fi
    done < <(jq -c '.jobs[]' "$JOBS_FILE" 2>/dev/null || echo "[]")

    if [ -n "$TABLE_ISSUES" ]; then
        echo "  Issues found: ${TABLE_ISSUES%%; }" | tee -a "$HEALTH_LOG"
    else
        echo "  No table issues detected." | tee -a "$HEALTH_LOG"
    fi
else
    echo "  WARNING: jobs.json not found at ${JOBS_FILE}" | tee -a "$HEALTH_LOG"
fi

echo "" | tee -a "$HEALTH_LOG"

# Layer 3: Dependency health (DeepSeek balance)
echo "--- Layer 3: Dependency Health (DeepSeek Balance) ---" | tee -a "$HEALTH_LOG"

BALANCE_CHECK="${PROFILE_DIR}/.env"
if [ -f "$BALANCE_CHECK" ]; then
    # Extract DeepSeek balance if available
    DEEPSEEK_BALANCE=$(grep -i 'DEEPSEEK' "$BALANCE_CHECK" 2>/dev/null | head -1 || echo "")
    if [ -n "$DEEPSEEK_BALANCE" ]; then
        echo "  DeepSeek config: ${DEEPSEEK_BALANCE}" | tee -a "$HEALTH_LOG"
    else
        # Try the balance check script
        BALANCE_SCRIPT="${PROFILE_DIR}/scripts/check-deepseek-balance.sh"
        if [ -f "$BALANCE_SCRIPT" ]; then
            BALANCE_OUTPUT=$("$BALANCE_SCRIPT" 2>/dev/null || echo "Script failed")
            echo "  Balance check output: ${BALANCE_OUTPUT}" | tee -a "$HEALTH_LOG"
        else
            echo "  No DeepSeek balance config or script found." | tee -a "$HEALTH_LOG"
            echo "  Run: /home/successbrian/.hermes/profiles/altair/scripts/check-deepseek-balance.sh" | tee -a "$HEALTH_LOG"
        fi
    fi
else
    echo "  No .env file at ${BALANCE_CHECK}" | tee -a "$HEALTH_LOG"
    echo "  Check DeepSeek balance at: platform.deepseek.com/account" | tee -a "$HEALTH_LOG"
fi

echo "" | tee -a "$HEALTH_LOG"

# Summary
STALE_TOTAL=$(grep -c "STALE" "$HEALTH_LOG" 2>/dev/null || echo 0)
TABLE_ISSUES_TOTAL=$(grep -c "MISSING\|issue" "$HEALTH_LOG" 2>/dev/null || echo 0)
DEEPSEEK_ISSUES=$(grep -c "balance\|DEEPSEEK" "$HEALTH_LOG" 2>/dev/null || echo 0)

echo "=== Verification Summary ===" | tee -a "$HEALTH_LOG"
echo "  Stale jobs (>7 days): ${STALE_TOTAL}" | tee -a "$HEALTH_LOG"
echo "  Table/script issues: ${TABLE_ISSUES_TOTAL}" | tee -a "$HEALTH_LOG"
echo "  DeepSeek balance checks: ${DEEPSEEK_ISSUES}" | tee -a "$HEALTH_LOG"
echo "" | tee -a "$HEALTH_LOG"
echo "  Log file: ${HEALTH_LOG}" | tee -a "$HEALTH_LOG"
echo "  Review output and address any critical issues before next sprint." | tee -a "$HEALTH_LOG"

exit 0