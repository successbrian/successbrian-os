#!/bin/bash
# Daily AI Agency Report - shows top prospects by combined_score

DB_PATH="/home/successbrian/.hermes/profiles/altair/ecosystem_central.db"
LOG_FILE="/home/successbrian/.hermes/profiles/altair/logs/daily_ai_agency_report.log"

mkdir -p "$(dirname "$LOG_FILE")"

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

log "Generating daily AI Agency report"

# Query top 10 companies by combined_score
SQL="
SELECT name, website, city, state, 
       ai_need_score, employee_count_est, revenue_est_real, 
       funding_stage, location_fit_score, target_fit_score, 
       combined_score, ideal_target_flag, signal_notes
FROM companies 
WHERE discovered_via = 'ai_agency'
ORDER BY combined_score DESC
LIMIT 10;
"

report=$(sqlite3 "$DB_PATH" "$SQL" -separator '|' 2>/dev/null)

if [[ -z "$report" ]]; then
    log "No companies found in database"
    exit 0
fi

echo ""
echo "============================================"
echo "🤖 AI AGENCY DAILY PROSPECT REPORT"
echo "Date: $(date '+%Y-%m-%d')"
echo "============================================"
echo ""

rank=1
while IFS='|' read -r name website city state ai_need employee_count revenue funding location_fit target_fit combined ideal_target signal_notes; do
    # Format output
    ideal_marker=""
    if [[ "$ideal_target" == "1" ]]; then
        ideal_marker=" ⭐ IDEAL TARGET"
    fi
    
    echo "${rank}. ${name}${ideal_marker}"
    echo "   Website: ${website:-N/A}"
    echo "   Location: ${city:-Unknown}, ${state:-Unknown}"
    echo "   AI Need Score: ${ai_need:-0}/10"
    echo "   Employees: ${employee_count:-?} | Revenue: \$${revenue:-?} | Funding: ${funding:-Unknown}"
    echo "   Location Fit: ${location_fit:-0} | Target Fit: ${target_fit:-0} | COMBINED: ${combined:-0}"
    echo "   Signals: ${signal_notes:-None}"
    echo ""
    ((rank++))
done <<< "$report"

echo "============================================"
echo "Total prospects in pipeline: $(sqlite3 "$DB_PATH" "SELECT COUNT(*) FROM companies WHERE discovered_via='ai_agency';")"
echo "Ideal targets: $(sqlite3 "$DB_PATH" "SELECT COUNT(*) FROM companies WHERE discovered_via='ai_agency' AND ideal_target_flag=1;")"
echo "============================================"

log "Daily AI Agency report generated"