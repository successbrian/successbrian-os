#!/usr/bin/env bash
# audit-null-goals.sh
# Logs goals with NULL initiative_id to a file for review.
# Usage: ./audit-null-goals.sh > null-goals-report.txt

DB_HOST="localhost"
DB_USER="altair"
DB_NAME="ecosystem_central"

psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" -t -A -c "
SELECT id, title, description
FROM public.goals
WHERE initiative_id IS NULL
ORDER BY id;
"