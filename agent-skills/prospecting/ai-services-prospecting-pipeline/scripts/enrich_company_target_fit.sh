#!/bin/bash
# Enrichment script for company target fitting
# Estimates employee count, revenue, funding, location and calculates fit scores

# Configuration
DB_PATH="/home/successbrian/.hermes/profiles/altair/ecosystem_central.db"
LOG_FILE="/home/successbrian/.hermes/profiles/altair/logs/enrich_company_target_fit.log"

# Ensure log directory exists
mkdir -p "$(dirname "$LOG_FILE")"

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

log "Starting company target fit enrichment"

# SQLite query to get companies discovered in last 24h that need enrichment
SQL="
SELECT id, name, website, city, state, country, 
       employee_count_est, revenue_est_real, funding_stage
FROM companies 
WHERE discovered_via = 'ai_agency' 
  AND (employee_count_est IS NULL 
       OR revenue_est_real IS NULL 
       OR funding_stage IS NULL
       OR city IS NULL
       OR state IS NULL)
  AND first_seen >= datetime('now', '-1 day');
"

# Process each company
sqlite3 "$DB_PATH" "$SQL" | while IFS='|' read -r id name website city state country employee_count_est revenue_est_real funding_stage; do
    # Skip header line
    if [[ "$id" == "id" ]]; then
        continue
    fi
    
    log "Processing company: $name (ID: $id)"
    
    # Initialize variables
    new_employee_count="$employee_count_est"
    new_revenue="$revenue_est_real"
    new_funding="$funding_stage"
    new_city="$city"
    new_state="$state"
    
    # 1. Estimate employee count if missing
    if [[ -z "$employee_count_est" || "$employee_count_est" == "NULL" ]]; then
        # Heuristic: job_count * 5 (rough estimate)
        job_count=$(sqlite3 "$DB_PATH" "SELECT job_count FROM companies WHERE id = $id;" | tail -n +2)
        if [[ -n "$job_count" && "$job_count" != "NULL" ]]; then
            estimated_emp=$((job_count * 5))
            # Cap at reasonable bounds
            if [[ $estimated_emp -lt 10 ]]; then estimated_emp=10; fi
            if [[ $estimated_emp -gt 1000 ]]; then estimated_emp=1000; fi
            new_employee_count=$estimated_emp
            log "  Estimated employee count: $new_employee_count (based on job_count: $job_count)"
        else
            # Default fallback
            new_employee_count=50
            log "  Using default employee count: $new_employee_count"
        fi
    fi
    
    # 2. Estimate revenue if missing
    if [[ -z "$revenue_est_real" || "$revenue_est_real" == "NULL" ]]; then
        # Industry heuristic: $200k per employee for services companies
        if [[ -n "$new_employee_count" && "$new_employee_count" != "NULL" ]]; then
            estimated_rev=$((new_employee_count * 200000))
            new_revenue=$estimated_rev
            log "  Estimated revenue: \$$new_revenue (based on $new_employee_count employees)"
        else
            new_revenue=1000000
            log "  Using default revenue: \$$new_revenue"
        fi
    fi
    
    # 3. Estimate funding stage if missing
    if [[ -z "$funding_stage" || "$funding_stage" == "NULL" ]]; then
        # Heuristic based on hiring patterns and news (would need external APIs in practice)
        # For now, default to Seed for companies with <50 employees, Series A for larger
        if [[ -n "$new_employee_count" && "$new_employee_count" != "NULL" ]]; then
            if [[ $new_employee_count -lt 50 ]]; then
                new_funding="Seed"
            else
                new_funding="Series A"
            fi
        else
            new_funding="Seed"
        fi
        log "  Estimated funding stage: $new_funding"
    fi
    
    # 4. Estimate location if missing (from website or basic heuristics)
    # In a real implementation, this would use IP geolocation or website parsing
    # For now, we'll leave as-is or set defaults if completely missing
    if [[ -z "$city" || "$city" == "NULL" ]]; then
        # Try to infer from website TLD or leave blank
        new_city="Unknown"
        log "  Setting city to: $new_city (unknown)"
    fi
    
    if [[ -z "$state" || "$state" == "NULL" ]]; then
        new_state="Unknown"
        log "  Setting state to: $new_state (unknown)"
    fi
    
    # 5. Calculate target_fit_score
    employee_fit=0
    revenue_fit=0
    funding_fit=0
    
    # Employee count fit: 1.0 for 50-200; linear ramp 0 at 25 to 1.0 at 50; 0.0 for <25
    if [[ -n "$new_employee_count" && "$new_employee_count" != "NULL" ]]; then
        if [[ $new_employee_count -ge 50 && $new_employee_count -le 200 ]]; then
            employee_fit=1.0
        elif [[ $new_employee_count -ge 25 && $new_employee_count -lt 50 ]]; then
            # Linear ramp: (emp-25)/(50-25)
            employee_fit=$(echo "scale=2; ($new_employee_count - 25) / 25" | bc)
        else
            employee_fit=0.0
        fi
    fi
    
    # Revenue fit: 1.0 for $1M-$10M; linear falloff outside
    if [[ -n "$new_revenue" && "$new_revenue" != "NULL" ]]; then
        rev_millions=$(echo "scale=2; $new_revenue / 1000000" | bc)
        if (( $(echo "$rev_millions >= 1.0" | bc -l) )) && (( $(echo "$rev_millions <= 10.0" | bc -l) )); then
            revenue_fit=1.0
        elif (( $(echo "$rev_millions < 1.0" | bc -l) )); then
            # Linear falloff below 1M
            revenue_fit=$(echo "scale=2; $rev_millions / 1.0" | bc)
        else
            # Linear falloff above 10M
            excess=$(echo "scale=2; ($rev_millions - 10.0) / 20.0" | bc)
            revenue_fit=$(echo "scale=2; 1.0 - $excess" | bc)
            # Ensure not negative
            if (( $(echo "$revenue_fit < 0" | bc -l) )); then
                revenue_fit=0.0
            fi
        fi
    fi
    
    # Funding fit: Seed/Series A = 1.0; Pre-Seed/Series B = 0.5; else 0.0
    case "$new_funding" in
        "Seed"|"Series A")
            funding_fit=1.0
            ;;
        "Pre-Seed"|"Series B")
            funding_fit=0.5
            ;;
        *)
            funding_fit=0.0
            ;;
    esac
    
    # Combined target fit score (weighted average)
    target_fit=$(echo "scale=4; (0.4 * $employee_fit) + (0.3 * $revenue_fit) + (0.3 * $funding_fit)" | bc)
    
    # 6. Calculate location_fit_score
    location_fit=0.0
    preferred_metros="Twin Cities Las Vegas Orlando Dallas OKC"
    preferred_states="MN WI NV FL TX OK"
    
    # Check for exact metro match
    if [[ -n "$city" && "$city" != "NULL" && "$city" != "Unknown" ]]; then
        for metro in $preferred_metros; do
            if [[ "$metro" == "$city" ]]; then
                location_fit=1.0
                break
            fi
        done
        
        # If no exact match, check for state match
        if (( $(echo "$location_fit == 0.0" | bc -l) )) && [[ -n "$state" && "$state" != "NULL" && "$state" != "Unknown" ]]; then
            for pref_state in $preferred_states; do
                if [[ "$pref_state" == "$state" ]]; then
                    location_fit=0.5
                    break
                fi
            done
        fi
    fi
    
    # 7. Calculate combined_score
    # Get ai_need_score from database
    ai_need_score=$(sqlite3 "$DB_PATH" "SELECT ai_need_score FROM companies WHERE id = $id;" | tail -n +2)
    if [[ -z "$ai_need_score" || "$ai_need_score" == "NULL" ]]; then
        ai_need_score=0
    fi
    
    # Normalize ai_need_score from 0-10 to 0-1 scale
    ai_need_normalized=$(echo "scale=4; $ai_need_score / 10.0" | bc)
    
    # Combined score: 0.5 * ai_need + 0.3 * target_fit + 0.2 * location_fit
    combined_score=$(echo "scale=4; (0.5 * $ai_need_normalized) + (0.3 * $target_fit) + (0.2 * $location_fit)" | bc)
    
    # 8. Determine ideal_target_flag (1 if within all preferred bands)
    ideal_target=0
    employee_ok=0
    revenue_ok=0
    funding_ok=0
    location_ok=0
    
    # Employee count check
    if [[ -n "$new_employee_count" && "$new_employee_count" != "NULL" ]]; then
        if [[ $new_employee_count -ge 50 && $new_employee_count -le 200 ]]; then
            employee_ok=1
        fi
    fi
    
    # Revenue check
    if [[ -n "$new_revenue" && "$new_revenue" != "NULL" ]]; then
        rev_millions=$(echo "scale=2; $new_revenue / 1000000" | bc)
        if (( $(echo "$rev_millions >= 1.0" | bc -l) )) && (( $(echo "$rev_millions <= 10.0" | bc -l) )); then
            revenue_ok=1
        fi
    fi
    
    # Funding check
    case "$new_funding" in
        "Seed"|"Series A")
            funding_ok=1
            ;;
    esac
    
    # Location check (at least state match)
    if [[ -n "$state" && "$state" != "NULL" && "$state" != "Unknown" ]]; then
        for preferred_state in $preferred_states; do
            if [[ "$preferred_state" == "$state" ]]; then
                location_ok=1
                break
            fi
        done
    fi
    
    if [[ $employee_ok -eq 1 && $revenue_ok -eq 1 && $funding_ok -eq 1 && $location_ok -eq 1 ]]; then
        ideal_target=1
    fi
    
    # 9. Update the database
    update_sql="
    UPDATE companies SET
        employee_count_est = $new_employee_count,
        revenue_est_real = $new_revenue,
        funding_stage = '$new_funding',
        city = '$new_city',
        state = '$new_state',
        location_fit_score = $location_fit,
        target_fit_score = $target_fit,
        combined_score = $combined_score,
        ideal_target_flag = $ideal_target,
        signals_updated_at = CURRENT_TIMESTAMP
    WHERE id = $id;
    "
    
    sqlite3 "$DB_PATH" "$update_sql"
    
    log "  Updated: emp=$new_employee_count, rev=\$${new_revenue}, funding=$new_funding, loc=($new_city,$new_state)"
    log "  Scores: employee_fit=$employee_fit, revenue_fit=$revenue_fit, funding_fit=$funding_fit, target_fit=$target_fit, location_fit=$location_fit, ai_need=$ai_need_score, combined=$combined_score, ideal_target=$ideal_target"
done

log "Company target fit enrichment completed"