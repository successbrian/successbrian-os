#!/bin/bash
# verify-idle-by-design.sh — Independently verify the enrichment-service-monitor's
# "inactive by design" claim for a given service by querying the task queue directly.
# This bypasses the monitor's psycopg2 query path which can miss tasks under load.
#
# Usage: ./verify-idle-by-design.sh <service_name> [task_type]
#   service_name: e.g. vera_enricher.service, msv-scraper@1.service
#   task_type:    optional, e.g. vera_enrich, msv_scraper (default: derive from service)
#
# Examples:
#   ./verify-idle-by-design.sh vera_enricher.service
#   ./verify-idle-by-design.sh vera_enricher.service vera_enrich
#   ./verify-idle-by-design.sh msv-scraper@1.service msv_scraper
#
# Returns exit 0 if idle-by-design confirmed (0 pending tasks), exit 1 if pending tasks found.

SERVICE="${1:?Usage: $0 <service_name> [task_type]}"
TASK_TYPE="${2:-}"
DB="people_unified"
PSQL="timeout 25 psql -h 127.0.0.1 -p 5432 -U successbrian -d $DB -t -A -c"

# Derive task_type from service name if not provided
if [ -z "$TASK_TYPE" ]; then
    case "$SERVICE" in
        vera_enricher.service)       TASK_TYPE="vera_enrich" ;;
        enrichment-monolith.service) TASK_TYPE="holehe_enrich" ;;
        gemini-enrichment.service)   TASK_TYPE="enrich" ;;
        msv-worker@*)                TASK_TYPE="msv_enrich" ;;
        msv-scraper@*)               TASK_TYPE="msv_scraper" ;;
        verified-msv-scraper@*)      TASK_TYPE="verified_msv_enrich" ;;
        msv-firefox@*)               TASK_TYPE="msv_scraper" ;;
        wildcard-worker@*)           TASK_TYPE="enrich" ;;
        *) echo "WARN: cannot derive task_type from $SERVICE — specify it as second arg"; exit 2 ;;
    esac
fi

# For msv-firefox and msv-scraper, check msv_scraper (collection task type), not their own
if [[ "$SERVICE" == msv-firefox@* ]] || [[ "$SERVICE" == msv-scraper@* ]]; then
    QUERY="SELECT COUNT(*) FROM people.tasks WHERE task_type = 'msv_scraper' AND status IN ('pending', 'queued');"
elif [ "$SERVICE" = "enrichment-monolith.service" ]; then
    QUERY="SELECT COUNT(*) FROM people.tasks WHERE task_type IN ('holehe_enrich', 'enrich') AND status IN ('pending', 'queued');"
else
    QUERY="SELECT COUNT(*) FROM people.tasks WHERE task_type = '$TASK_TYPE' AND status IN ('pending', 'queued');"
fi

COUNT=$($PSQL "$QUERY" 2>&1)
PSQL_EXIT=$?

if [ $PSQL_EXIT -ne 0 ]; then
    echo "ERROR: psql query failed (check DB connection, people_unified schema)"
    echo "SQL: $QUERY"
    exit 2
fi

echo "Service: $SERVICE"
echo "Task type checked: $TASK_TYPE"
echo "Pending+queued tasks: $COUNT"

if [ "$COUNT" = "0" ] || [ -z "$COUNT" ]; then
    echo "Status: IDLE BY DESIGN — no pending work, service inactive is expected"
    exit 0
else
    echo "Status: ACTIVE WORK REQUIRED — $COUNT pending task(s), service should be running"
    exit 1
fi
