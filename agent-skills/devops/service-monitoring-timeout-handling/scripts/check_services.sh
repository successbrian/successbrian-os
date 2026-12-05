#!/bin/bash
# check_services.sh — Quick verification of all enrichment-service-monitor targets
# Usage: sudo bash scripts/check_services.sh
# Output: Active/Inactive/Failed counts + orphan process detection

echo "=== Enrichment Service Monitor — Service Verification ==="
echo "Timestamp: $(date -Is)"
echo ""

# Read services from the monitor script itself (source of truth)
SERVICES=$(grep -oP '"[^"]+\.service"' /home/successbrian/.hermes/profiles/altair/skills/devops/enrichment-service-monitor/scripts/enrichment_service_monitor.py | tr -d '"' | sort)

TOTAL=0; ACTIVE=0; INACTIVE=0; FAILED=0
INACTIVE_LIST=""

for svc in $SERVICES; do
    TOTAL=$((TOTAL + 1))
    status=$(systemctl is-active "$svc" 2>/dev/null || echo "unknown")
    case "$status" in
        active)  ACTIVE=$((ACTIVE + 1)) ;;
        failed)  FAILED=$((FAILED + 1)); INACTIVE_LIST="$INACTIVE_LIST  $svc (FAILED)\n" ;;
        *)       INACTIVE=$((INACTIVE + 1)); INACTIVE_LIST="$INACTIVE_LIST  $svc ($status)\n" ;;
    esac
done

echo "Services monitored: $TOTAL"
echo "  Active:   $ACTIVE"
echo "  Inactive: $INACTIVE"
echo "  Failed:   $FAILED"
echo ""

if [ "$INACTIVE" -gt 0 ] || [ "$FAILED" -gt 0 ]; then
    echo "--- NOT ACTIVE ---"
    echo -e "$INACTIVE_LIST"
else
    echo "All $TOTAL services active — no action needed."
fi

echo ""
echo "=== Orphan Process Check ==="
# Find processes matching service names that aren't managed by systemd
for svc in $SERVICES; do
    base=$(echo "$svc" | sed 's/\.service$//' | sed 's/@.*//')
    systemd_pid=$(systemctl show "$svc" --property=MainPID --value 2>/dev/null)
    if [ "$systemd_pid" != "0" ] && [ -n "$systemd_pid" ]; then
        running_pids=$(pgrep -f "$base" 2>/dev/null)
        for pid in $running_pids; do
            if [ "$pid" != "$systemd_pid" ]; then
                cmd=$(ps -p "$pid" -o cmd= 2>/dev/null)
                echo "  ORPHAN: $pid ($base) — cmd: $cmd"
            fi
        done
    fi
done

if [ "$ACTIVE" -eq "$TOTAL" ]; then
    echo "No orphan processes detected."
fi

echo ""
echo "=== Monitor Timer ==="
systemctl is-active enrichment-service-monitor.timer 2>/dev/null || echo "TIMER NOT ACTIVE"
echo "Next scheduled run:"
systemctl list-timers --all 2>/dev/null | grep enrichment-service-monitor | head -1
