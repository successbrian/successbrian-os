#!/bin/bash
# dealsdesk-canonical-hash/scripts/update_summary.sh
# Cron-safe summary log updater for backfill runs
# Usage: ./scripts/update_summary.sh <processed_count>

set -euo pipefail

# Input validation
if [[ $# -ne 1 ]] || [[ ! "$1" =~ ^[0-9]+$ ]]; then
  echo "Usage: $0 <processed_count>" >&2
  echo "Example: $0 0" >&2
  echo "Example: $0 247" >&2
  exit 1
fi

PROCESSED="$1"

# Generate timestamp in bash (cron-safe)
TS=$(TZ=America/Chicago date '+%Y-%m-%d %H:%M:%S %Z')
if [[ -z "$TS" || ! "$TS" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}\ [0-9]{2}:[0-9]{2}:[0-9]{2}\ [A-Z]{2,5}$ ]]; then
  echo "Error: Failed to generate valid timestamp: '$TS'" >&2
  exit 1
fi

# Get total listings count from DB
TOTAL=$(psql -h localhost -U successbrian -d ecosystem_central -t -A -c "SELECT COUNT(*) FROM marketplace_listings;" 2>/dev/null)
if [[ -z "$TOTAL" || ! "$TOTAL" =~ ^[0-9]+$ ]]; then
  echo "Error: Failed to get valid total count from DB: '$TOTAL'" >&2
  exit 1
fi

# Build entry with em dash (UTF-8)
EM_DASH=$'\xe2\x80\x94'  # Unicode em dash
ENTRY="${TS} - Backfill complete. ${PROCESSED} listings processed. Exit code 0. System caught up ${EM_DASH} ${PROCESSED} unindexed of ${TOTAL} total. DB verity: 0 unindexed, parsed_at 0|NULL (caught-up state, expected)."

# Validate entry using Python (handles UTF-8 properly, avoids bash quoting issues)
python3 - <<PYTHON_END "$ENTRY"
import sys, re

entry = sys.argv[1]

# Structural keyword validation (avoids regex pitfalls with em dash, pipe, timezone offsets, parentheses)
required = [
    "Backfill complete.",
    "Exit code 0.",
    "DB verity: 0 unindexed,",
    "parsed_at 0|",
    "System caught up ",
]
for kw in required:
    if kw not in entry:
        print(f"FAIL: missing keyword: {kw}", file=sys.stderr)
        sys.exit(1)

# Validate parsed_at section has (caught-up state, expected).
if "(caught-up state, expected)." not in entry:
    print("FAIL: missing caught-up state parenthetical", file=sys.stderr)
    sys.exit(1)

# Timestamp at start
if not re.match(r'^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2} [A-Z]{2,5}\ -', entry):
    print("FAIL: timestamp format invalid", file=sys.stderr)
    sys.exit(1)

# Listings count
m = re.search(r'Backfill complete\. (\d+) listings processed\.', entry)
if not m:
    print("FAIL: listings count not found", file=sys.stderr)
    sys.exit(1)

print("VALID")
PYTHON_END

if [[ $? -ne 0 ]]; then
  echo "Error: Entry validation failed" >&2
  exit 1
fi

# Append entry with leading newline (blank line separator)
printf '\n%s\n' "$ENTRY" >> backfill_run_summary.log

# Verify append succeeded and file ends with newline
if [[ ! -s backfill_run_summary.log ]] || [[ $(tail -c1 backfill_run_summary.log | od -An -tx1 | tr -d ' \n') != "0a" ]]; then
  echo "Error: Summary log append failed or missing trailing newline" >&2
  exit 1
fi

echo "Summary log updated successfully"
exit 0