#!/usr/bin/env bash
# Run the deduplication SQL for people.people by (first_name, last_name)
# This script assumes you have psql and the environment variables set for the connection.
# It runs the SQL in references/dedupe-people.sql

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_DIR="$(dirname "$SCRIPT_DIR")"
SQL_FILE="${SKILL_DIR}/references/dedupe-people.sql"

if [[ ! -f "$SQL_FILE" ]]; then
    echo "Error: SQL file not found at $SQL_FILE"
    exit 1
fi

echo "Running deduplication SQL..."
psql -v ON_ERROR_STOP=1 -f "$SQL_FILE"
echo "Deduplication completed."

# Optionally, create the unique index after deduplication
echo "Creating unique index on (first_name, last_name)..."
psql -v ON_ERROR_STOP=1 -c "
CREATE UNIQUE INDEX IF NOT EXISTS idx_people_name_unique
ON people.people (first_name, last_name);
"
echo "Unique index created."

echo "All done."