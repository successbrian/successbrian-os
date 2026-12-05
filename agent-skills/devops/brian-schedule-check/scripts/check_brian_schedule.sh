#!/bin/bash
# Pre-flight: check Brian's schedule before every response
# Source: ecosystem_central.life_calendar (single source of truth)
# Usage: bash check_brian_schedule.sh now|today|tomorrow|week|is-available

SCRIPT_DIR="/home/agents/workspace/scripts"
CALENDAR_SCRIPT="$SCRIPT_DIR/calendar.sh"

if [ ! -f "$CALENDAR_SCRIPT" ]; then
    echo "⚠️  Calendar script not found at $CALENDAR_SCRIPT"
    echo "Brian's schedule: UNKNOWN"
    exit 1
fi

mode="${1:-now}"

case "$mode" in
    now)
        result=$(bash "$CALENDAR_SCRIPT" now 2>/dev/null)
        ;;
    today|tomorrow|week)
        result=$(bash "$CALENDAR_SCRIPT" "$mode" 2>/dev/null)
        ;;
    is-available)
        bash "$CALENDAR_SCRIPT" is-available
        exit 0
        ;;
    *)
        echo "Usage: check_brian_schedule.sh now|today|tomorrow|week|is-available"
        exit 1
        ;;
esac

echo "$result"
